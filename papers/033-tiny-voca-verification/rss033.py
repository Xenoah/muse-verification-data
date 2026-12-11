import resource, sys
sys.path.insert(0, ".")
from bench033 import synth, SENTENCES
import onnxruntime as ort
opts = ort.SessionOptions(); opts.intra_op_num_threads = 1
s = ort.InferenceSession("model.onnx", sess_options=opts, providers=["CPUExecutionProvider"])
a = synth(s, SENTENCES[3], 0)
print("peak RSS MB", round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024, 1))
print("audio sec", round(len(a)/24000, 3))
