#identity as coordinate
#define coordinate plot as list

#happiness- sadness, anger-placid, excited-dull, logical-illogical, need-null, hate-null, trust-distrust, respect-null, identity-opposing
spectrums = ["happiness", "anger", "excited", "logical", "need", "hate", "trust", "respect", "identity", "itercount"]

encyclopedia = {
    "hello": [0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 1],
    "burger": [0.8, 0.3, 0.7, 0.4, 0.6, 0.4, 0.5, 0.5, 0.2, 1],

}




def feedback(s) -> None:
    words = s.split()
    spec = ratesentence(s)
    specnormal = [(x-0.5)/2+0.5 for x in spec]
    for word in words:
        if word not in encyclopedia:
            encyclopedia[word] = specnormal
        else:
            for i in range(len(encyclopedia[word]) - 1):
                if encyclopedia[word][i]-spec[i] > 0.3:
                    encyclopedia[word][i] = (encyclopedia[word][i]*encyclopedia[word][-1] + spec[i]) / (encyclopedia[word][-1]+1)
            encyclopedia[word][-1] += 1

def ratesentence(s) -> list:
    words = s.split()
    spectrum = [[],[],[],[],[],[],[],[],[],0]
    for word in words:
        if word in encyclopedia:
            for i in range(len(spectrum) - 1):
                spectrum[i].append(encyclopedia[word][i])
    for i in range(len(spectrum) - 1):
        if len(spectrum[i]) > 0:
            spectrum[i] = sum(spectrum[i]) / len(spectrum[i])
    return spectrum

def pickword(convspectrum) -> str:
    bestword = None
    bestscore = float('inf')
    for word, spectrum in encyclopedia.items():
        score = sum((spectrum[i] - convspectrum[i])**2 for i in range(len(convspectrum) - 1))
        if score < bestscore:
            bestscore = score
            bestword = word
    return bestword

def analyzeinput(s):
    sent = s.replace("the", "").replace(",", "")
    words = sent.lower().split(" ")

    if "are" in words[0] or "is" in words[0]:
        type = "bool"
        subject = words[words.index("is") if "is" in words else words.index("are") + 1]

    words = sent.replace("is", "").replace("are", "").lower().split(" ")
    if "what" in words[0] or "who" in words[0] or "where" in words[0] or "when" in words[0] or "why" in words[0]:
        type = "object"
        subject = words[words.index("is") if "is" in words else words.index("are") + 1]
    elif "how" in words[0:1]:
        type = "adjective"
    else:
        type = "statement"

    