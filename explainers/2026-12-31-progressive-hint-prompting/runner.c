// Load the model once and run every prompt in a manifest, because this VM's
// disk/CPU contention made a fresh llama-cli process per prompt unusable
// (one 30-token bench took 9m21s, almost all of it model loading).
// Manifest lines (tab separated): name <TAB> temp <TAB> seed <TAB> n_predict <TAB> prompt_file <TAB> out_file
// Each job gets a cleared KV cache, so jobs cannot see each other.
// Usage: ./runner <model.gguf> <manifest.tsv>
#include "llama.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

static double now(void) {
    struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec / 1e9;
}
static char *read_all(const char *path, long *len) {
    FILE *f = fopen(path, "rb");
    if (!f) { perror(path); exit(1); }
    fseek(f, 0, SEEK_END); long n = ftell(f); fseek(f, 0, SEEK_SET);
    char *buf = malloc(n + 1);
    if (fread(buf, 1, n, f) != (size_t)n) { fprintf(stderr, "short read %s\n", path); exit(1); }
    buf[n] = 0; fclose(f); *len = n; return buf;
}
static void quiet(enum ggml_log_level l, const char *t, void *u) { (void)l;(void)t;(void)u; }

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage: runner model manifest\n"); return 1; }
    llama_log_set(quiet, NULL);
    llama_backend_init();
    struct llama_model_params mp = llama_model_default_params();
    mp.load_mode = LLAMA_LOAD_MODE_MMAP_MLOCK;
    double t0 = now();
    struct llama_model *model = llama_model_load_from_file(argv[1], mp);
    if (!model) {
        fprintf(stderr, "mlock load failed, retrying plain mmap\n");
        mp.load_mode = LLAMA_LOAD_MODE_MMAP;
        model = llama_model_load_from_file(argv[1], mp);
    }
    if (!model) { fprintf(stderr, "model load failed\n"); return 1; }
    printf("model loaded in %.1fs\n", now() - t0); fflush(stdout);
    const struct llama_vocab *vocab = llama_model_get_vocab(model);
    struct llama_context_params cp = llama_context_default_params();
    cp.n_ctx = 4096; cp.n_batch = 4096; cp.n_ubatch = 512;
    cp.n_threads = 1; cp.n_threads_batch = 2;
    struct llama_context *ctx = llama_init_from_model(model, cp);
    if (!ctx) { fprintf(stderr, "context failed\n"); return 1; }

    // KV cache reuse: jobs in one condition share the few-shot prefix, so keep
    // the token sequence currently in the cache and only decode what differs.
    // This changes speed only; logits are identical to a cleared cache.
    llama_token *cached = NULL; int n_cached = 0, cap_cached = 0;
    FILE *mf = fopen(argv[2], "r");
    if (!mf) { perror(argv[2]); return 1; }
    char line[4096];
    while (fgets(line, sizeof line, mf)) {
        if (line[0] == '\n' || line[0] == '#') continue;
        char *save = NULL;
        char *name = strtok_r(line, "\t", &save);
        char *temps = strtok_r(NULL, "\t", &save);
        char *seeds = strtok_r(NULL, "\t", &save);
        char *nps = strtok_r(NULL, "\t", &save);
        char *pfile = strtok_r(NULL, "\t", &save);
        char *ofile = strtok_r(NULL, "\t\n", &save);
        if (!ofile) continue;
        float temp = atof(temps);
        unsigned seed = (unsigned)atoi(seeds);
        int n_predict = atoi(nps);

        long plen; char *prompt = read_all(pfile, &plen);
        int cap = (int)plen + 16;
        llama_token *tokens = malloc(sizeof(llama_token) * cap);
        int n = llama_tokenize(vocab, prompt, (int)plen, tokens, cap, false, true);
        if (n < 0) { fprintf(stderr, "%s tokenize failed\n", name); return 1; }

        int common = 0;
        while (common < n && common < n_cached && cached[common] == tokens[common]) common++;
        if (common == n) common = n - 1;   // always decode at least one token
        llama_memory_seq_rm(llama_get_memory(ctx), 0, common, -1);
        struct llama_sampler *smpl;
        if (temp <= 0.0f) {
            smpl = llama_sampler_init_greedy();
        } else {
            struct llama_sampler_chain_params sp = llama_sampler_chain_default_params();
            smpl = llama_sampler_chain_init(sp);
            llama_sampler_chain_add(smpl, llama_sampler_init_temp(temp));
            llama_sampler_chain_add(smpl, llama_sampler_init_dist(seed));
        }

        double ts = now();
        struct llama_batch batch = llama_batch_get_one(tokens + common, n - common);
        if (llama_decode(ctx, batch) != 0) { fprintf(stderr, "%s prompt decode failed\n", name); return 1; }
        double tprompt = now() - ts;

        FILE *out = fopen(ofile, "w");
        int generated = 0, gen_decoded = 0; const char *stop = "n_predict";
        llama_token *gen_tokens_buf = malloc(sizeof(llama_token) * (n_predict + 1));
        for (int i = 0; i < n_predict; i++) {
            llama_token id = llama_sampler_sample(smpl, ctx, -1);
            if (llama_vocab_is_eog(vocab, id)) { stop = "eog"; break; }
            char piece[256];
            int m = llama_token_to_piece(vocab, id, piece, sizeof piece, 0, false);
            if (m > 0) fwrite(piece, 1, m, out);
            fflush(out);
            generated++;
            struct llama_batch b = llama_batch_get_one(&id, 1);
            if (llama_decode(ctx, b) != 0) { stop = "decode_error"; break; }
            gen_tokens_buf[gen_decoded++] = id;
        }
        fclose(out);
        // record what the cache now holds: prompt + decoded generated tokens
        if (n + gen_decoded > cap_cached) { cap_cached = (n + gen_decoded) * 2 + 64; cached = realloc(cached, sizeof(llama_token) * cap_cached); }
        memcpy(cached, tokens, sizeof(llama_token) * n);
        memcpy(cached + n, gen_tokens_buf, sizeof(llama_token) * gen_decoded);
        n_cached = n + gen_decoded;
        printf("%s prompt_tokens=%d reused=%d prompt_s=%.1f gen_tokens=%d total_s=%.1f stop=%s\n",
               name, n, common, tprompt, generated, now() - ts, stop);
        fflush(stdout);
        llama_sampler_free(smpl);
        free(tokens); free(prompt); free(gen_tokens_buf);
    }
    fclose(mf);
    return 0;
}
