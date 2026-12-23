#!/usr/bin/env python3
"""Corpus, queries, BM25 for the HyDE lexical-version measurement (2026-12-22)."""
import math, os, re
from collections import Counter

OUT = os.path.dirname(os.path.abspath(__file__))

# (id, query [colloquial paraphrase, key technical terms avoided], gold document)
DATA = [
 ("sky", "How come the sky looks blue at noon but turns orange near sunset?",
  "Rayleigh scattering explains the color of the sky. Sunlight entering the atmosphere is scattered by air molecules, and the scattering strength grows rapidly as wavelength shortens, so blue light is scattered far more strongly than red light. Observers therefore see blue light arriving from every direction. Near sunset the light travels a longer path through the atmosphere, most blue is scattered away, and the remaining direct light appears orange and red."),
 ("chlorophyll", "Why do most leaves and grass look green instead of some other color?",
  "Leaves appear green because of chlorophyll, the pigment inside chloroplasts that drives photosynthesis. Chlorophyll absorbs light strongly in the blue and red parts of the spectrum but reflects and transmits green wavelengths, so the reflected light reaching the eye is dominated by green. In autumn chlorophyll breaks down, other pigments become visible, and leaves turn yellow or red."),
 ("tides", "Why does the sea level at the beach go up and down twice every day?",
  "Ocean tides are caused mainly by the gravitational pull of the Moon. The Moon's gravity draws the ocean water on the side facing it into a bulge, and inertia creates a second bulge on the opposite side of Earth. As Earth rotates, coastal locations pass through both bulges, producing two high tides and two low tides each day. The Sun also contributes, and spring tides occur when the Sun, Moon, and Earth align."),
 ("thunder", "Why do we always see the flash before we hear the rumble during a storm?",
  "Lightning and thunder happen at the same moment, but light travels at about 300,000 kilometers per second while sound moves through air at only about 343 meters per second. The flash therefore reaches an observer almost instantly, whereas the thunder arrives later. Counting the seconds between the flash and the sound and dividing by three gives a rough distance to the storm in kilometers."),
 ("seasons", "Why is it hot in July in one half of the world but cold in the other half?",
  "The seasons are caused by the tilt of Earth's rotation axis, about 23.5 degrees, relative to its orbit around the Sun. As Earth revolves, the tilt makes first one hemisphere and then the other lean toward the Sun, changing the angle of sunlight and the length of the day. The hemisphere tilted toward the Sun receives more direct, concentrated solar energy and experiences summer, while the other has winter."),
 ("rust", "Why do iron nails left outside turn brown and flaky after a while?",
  "Rust is hydrated iron oxide, formed when iron reacts with oxygen in the presence of water. This oxidation is an electrochemical process: iron atoms lose electrons, oxygen is reduced, and the resulting reddish-brown compound, rust, is porous and flakes away, exposing fresh metal underneath. Salt water accelerates corrosion. Unlike aluminium, whose oxide forms a protective layer, iron keeps rusting until the object is consumed."),
 ("vaccine", "How can a shot given once protect someone from a disease years later?",
  "Vaccines train the immune system by presenting it with a harmless form of a pathogen, such as an inactivated virus, a weakened strain, or a single protein antigen. The immune system responds by producing antibodies and, crucially, memory B cells and T cells. If the real pathogen appears years later, these memory cells recognize it and mount a much faster and stronger response, usually preventing serious illness."),
 ("richter", "How do scientists assign a number to how strong an earthquake was?",
  "Earthquakes are recorded by seismographs, instruments that measure ground motion. The Richter scale assigns a magnitude based on the logarithm of the amplitude of the largest seismic wave recorded. Because the scale is logarithmic, each whole-number increase corresponds to about ten times greater wave amplitude and roughly thirty-two times more energy released. Modern practice often uses the moment magnitude scale, which is based on the total energy of the rupture."),
 ("gps", "How does a phone figure out exactly where it is using satellites?",
  "The Global Positioning System determines position by trilateration. A receiver measures how long radio signals from several GPS satellites take to arrive; since the signals travel at the speed of light, each travel time gives a distance from a satellite whose position is known precisely. Combining distances from at least four satellites fixes the receiver's position and corrects its clock. Extremely accurate atomic clocks aboard the satellites make the timing possible."),
 ("blackhole", "What is the point of no return around a black hole called, and why can't light escape?",
  "The event horizon is the boundary around a black hole from which nothing, not even light, can escape. Inside this boundary the escape velocity exceeds the speed of light, so all paths lead toward the central singularity, where matter is crushed to extreme density. The size of the event horizon is given by the Schwarzschild radius, which grows in proportion to the mass of the black hole."),
 ("antibiotics", "Why do some bacterial infections stop responding to medicines that used to work?",
  "Antibiotic resistance evolves by natural selection. In any large bacterial population a few individuals carry genes that let them survive an antibiotic, for example by pumping the drug out or breaking it down with an enzyme. The drug kills the susceptible bacteria, the resistant survivors multiply, and the resistance genes spread, sometimes between species on plasmids. Overuse and incomplete courses of antibiotics accelerate this selection."),
 ("rainbow", "Why does sunlight sometimes turn into a colored arc after rain?",
  "A rainbow forms when sunlight is refracted, reflected, and dispersed inside raindrops. Entering a droplet, the light bends and splits into its component colors because refraction depends on wavelength; it then reflects off the back of the droplet and refracts again on leaving. The geometry sends the separated colors toward the observer at a fixed angle, producing the familiar arc of a spectrum opposite the Sun."),
 ("lift", "What keeps a heavy passenger plane up in the air?",
  "An airplane wing generates lift because of its airfoil shape and angle of attack. Air flowing over the wing is deflected downward, and by Newton's third law the wing is pushed upward; the pressure distribution around the wing, with faster flow and lower pressure above, is part of the same picture. Lift must exceed the weight of the aircraft, and thrust from the engines must overcome drag, for sustained flight."),
 ("greenhouse", "Why does adding invisible gases to the air make the whole planet warmer?",
  "Greenhouse gases such as carbon dioxide, methane, and water vapor are transparent to incoming visible sunlight but absorb outgoing infrared radiation emitted by Earth's surface. They re-radiate part of this energy back downward, slowing the escape of heat to space. This greenhouse effect keeps the planet warmer than it would otherwise be, and increasing the concentration of these gases strengthens the effect and raises average temperatures."),
 ("superconductor", "Is there a material that can carry electric current forever without losing energy?",
  "Superconductors are materials that, below a critical temperature, conduct electricity with exactly zero resistance, so a current can flow indefinitely without losing energy as heat. They also expel magnetic fields, the Meissner effect, which allows them to levitate above magnets. Most superconductors must be cooled with liquid helium or nitrogen, and they are used in MRI magnets, maglev trains, and sensitive detectors."),
 ("dna", "How is the instruction book of a living cell written, and what are its letters?",
  "Genetic information is stored in DNA, a double helix of two strands held together by pairs of nucleotide bases. There are four bases: adenine pairs with thymine, and cytosine pairs with guanine. The sequence of these bases along a gene encodes the order of amino acids in a protein. During replication the strands separate and each serves as a template for a new strand, copying the information."),
 ("mri", "How can a hospital machine take pictures of soft tissue inside the body without X-rays?",
  "Magnetic resonance imaging places the patient in a strong magnetic field, which aligns hydrogen nuclei in body water. Radio-frequency pulses knock these protons out of alignment, and as they relax back they emit signals that depend on their local environment. Gradient fields encode position, and a computer reconstructs cross-sectional images. Because different soft tissues have different water content and relaxation times, MRI shows them with excellent contrast and uses no ionizing radiation."),
 ("fiber", "How can a signal travel through a bent glass thread without leaking out?",
  "Optical fibers guide light by total internal reflection. The fiber has a core of high refractive index surrounded by cladding of lower refractive index; light entering at a shallow angle strikes the boundary above the critical angle and is reflected completely back into the core, zigzagging along the fiber even around bends. This allows pulses of light to carry data over long distances with very low loss."),
 ("penicillin", "How was the first famous antibiotic discovered by accident in a laboratory?",
  "In 1928 Alexander Fleming noticed that a mold contaminating one of his culture plates had killed the surrounding staphylococci bacteria. The mold, Penicillium, was secreting a substance that destroyed the bacteria, which Fleming named penicillin. A decade later Florey and Chain turned it into a usable drug. Penicillin works by interfering with the construction of bacterial cell walls, causing the cells to burst."),
 ("bat", "How do bats find flying insects in complete darkness?",
  "Bats navigate and hunt by echolocation. They emit ultrasonic calls, sounds far above the range of human hearing, and listen to the echoes returning from objects. From the delay, direction, and frequency shift of the echoes the bat builds a picture of its surroundings and can track moving prey such as moths with remarkable precision, adjusting its calls as it closes in."),
]

QUERIES = [(qid, q) for qid, q, d in DATA]
DOCS = [(qid, d) for qid, q, d in DATA]
GOLD = {qid: qid for qid, q, d in DATA}

PROMPT = ("Write a short passage that answers the question. "
          "Write as if it were a paragraph from an encyclopedia article.\n\nQuestion: {q}\nPassage:")

def tokens(text):
    return re.findall(r"[a-z0-9]+", text.lower())

class BM25:
    def __init__(self, docs):
        self.ids = [i for i, _ in docs]
        self.toks = {i: tokens(t) for i, t in docs}
        self.len = {i: len(v) for i, v in self.toks.items()}
        self.avgdl = sum(self.len.values()) / max(1, len(self.len))
        self.df = Counter()
        for v in self.toks.values():
            for w in set(v):
                self.df[w] += 1
        self.N = len(docs)
    def rank(self, query_text, k1=1.5, b=0.75):
        q = Counter(tokens(query_text))
        scores = {}
        for doc_id in self.ids:
            tf = Counter(self.toks[doc_id])
            s = 0.0
            for w, qw in q.items():
                if w not in tf:
                    continue
                idf = math.log(1 + (self.N - self.df[w] + 0.5) / (self.df[w] + 0.5))
                denom = tf[w] + k1 * (1 - b + b * self.len[doc_id] / self.avgdl)
                s += qw * idf * (tf[w] * (k1 + 1) / denom)
            scores[doc_id] = s
        return sorted(self.ids, key=lambda i: -scores[i]), scores

def metrics(ranking, gold):
    rank = ranking.index(gold) + 1 if gold in ranking else 999
    return dict(rank=rank, recall1=1.0 if rank <= 1 else 0.0,
                recall5=1.0 if rank <= 5 else 0.0,
                mrr=1.0 / rank if rank <= 20 else 0.0)
