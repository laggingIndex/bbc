import re
import math
import json
from pathlib import Path

spectrums = ['happiness', 'anger', 'excited', 'logical', 'need',
             'hate', 'trust', 'respect', 'identity', 'itercount']
DIM = len(spectrums) - 1
NEUTRAL = [0.5] * DIM
INHERITANCE = 0.5
NEGATION_WEIGHTS = [1, 1, 0, 0, 0, 1, 1, 1, 1]
MEMORY_FILE = Path('coordinate_memory.json')

seed = {
    'hello':'555555555', 'burger':'837464552',
    'the':'555655555', 'be':'555655557', 'to':'555665555',
    'of':'555655555', 'and':'645754666', 'a':'555555555',
    'in':'555655556', 'that':'555655554', 'have':'745644657',
    'it':'555555553', 'for':'645674666', 'not':'365756342',
    'on':'556655555', 'with':'736563777', 'he':'555555554',
    'as':'555755555', 'you':'555565665', 'do':'647664657',
    'at':'555655555', 'this':'555655557', 'but':'465755454',
    'his':'555555554', 'by':'555655555', 'from':'555655554',
    'they':'555555554', 'we':'736663879', 'say':'556665556',
    'her':'555555554', 'she':'555555554', 'or':'555755555',
    'an':'555555555', 'will':'647674757', 'my':'645564769',
    'one':'554855556', 'all':'647764666', 'would':'645664556',
    'there':'555655553', 'their':'555555554', 'what':'557875555',
    'so':'556855655', 'up':'748564656', 'out':'556555553',
    'if':'555965455', 'about':'556665555', 'who':'556875556',
    'get':'747684657', 'which':'556875555', 'go':'648564556',
    'when':'556865555', 'make':'748773668', 'can':'737763867',
    'like':'917571889', 'time':'554865665', 'no':'274647341',
    'just':'544744665', 'him':'555555554', 'know':'735943878',
    'take':'557685557', 'people':'646564666', 'into':'556655556',
    'year':'554855655', 'your':'555565665', 'good':'917751999',
    'some':'555655555', 'could':'646764556', 'them':'555555554',
    'see':'646854756', 'other':'556655553', 'than':'555855555',
    'then':'555855655', 'now':'558675657', 'look':'647764656',
    'only':'454765555', 'come':'737563767', 'its':'555555554',
    'over':'554645554', 'think':'635963678', 'also':'645754666',
    'back':'645564656', 'after':'555855655', 'use':'646874667',
    'two':'554855555', 'how':'557985555', 'our':'736563879',
    'work':'646883787', 'first':'747864677', 'well':'826742888',
    'way':'556765656', 'even':'556755555', 'new':'839672666',
    'want':'658594558', 'because':'545954765', 'any':'555665555',
    'these':'555655556', 'give':'826651888', 'day':'646654655',
    'most':'646764666', 'us':'736563879', 'bad':'197359111',
}
encyclopedia = {word: [int(x)/10 for x in digits] + [1]
                for word, digits in seed.items()}
encyclopedia['i'] = [.5,.5,.5,.5,.6,.5,.7,.6,1.,1]
encyclopedia['me'] = [.5,.5,.5,.5,.7,.5,.7,.6,1.,1]

boolwords = {'is', 'are'}
objectwords = {'what', 'who', 'where', 'when', 'why'}
adjectivewords = {'how'}
structuralwords = boolwords | objectwords | adjectivewords | {'the','a','an','or'}

associations = {}

def tkz(s):
    return re.findall(r"\b\w+\b", s.lower())

def neg(vector):
    return [x + w*(1-2*x) for x,w in zip(vector[:DIM], NEGATION_WEIGHTS)]

def contextwords(s):
    result = []
    negative = False
    for word in tkz(s):
        if word == 'not':
            negative = not negative
        elif word not in structuralwords:
            result.append((word, negative))
            negative = False
    return result

def mean(vectors):
    return [sum(v[i] for v in vectors)/len(vectors) for i in range(DIM)] if vectors else NEUTRAL.copy()

def ratesentence(s):
    return mean([neg(encyclopedia[w]) if n else encyclopedia[w][:DIM]
                 for w,n in contextwords(s) if w in encyclopedia])

def infer(vector):
    return [0.5 + INHERITANCE*(x-0.5) for x in vector[:DIM]] + [1]

def feedback(s):
    entries = contextwords(s)
    snapshot = {w: encyclopedia[w][:] for w,n in entries if w in encyclopedia}
    # Unknown words inherit contextual coordinates. 
    # negated unknowns are inferred by reversing the contextual transformation
    for word in dict.fromkeys(w for w,n in entries):
        occurrences = [n for w,n in entries if w == word]
        others = [neg(snapshot[w]) if n else snapshot[w][:DIM]
                  for w,n in entries if w != word and w in snapshot]
        if not others:
            continue
        target = mean(others)
        if word not in snapshot:
            encyclopedia[word] = infer(neg(target) if all(occurrences) else target)
        elif not any(occurrences):
            count = snapshot[word][-1]
            encyclopedia[word] = [(snapshot[word][i]*count+target[i])/(count+1)
                                   for i in range(DIM)] + [count+1]
    # No known context: register unknown words as provisional neutral entries.
    for word,n in entries:
        encyclopedia.setdefault(word, NEUTRAL.copy()+[1])
    # Only affirmative co-occurrences serve as positive retrieval evidence.
    positive = list(dict.fromkeys(w for w,n in entries if not n))
    for w in positive:
        for other in positive:
            if other != w:
                links = associations.setdefault(w,{})
                links[other] = links.get(other,0)+1

def distance(a,b):
    return math.sqrt(sum((a[i]-b[i])**2 for i in range(DIM)))

def pickword(vector, candidates=None, exclude=(), subject=None):
    pool = encyclopedia if candidates is None else candidates
    available = [w for w in pool if w in encyclopedia and w not in exclude
                 and w not in structuralwords and w != 'not']
    if not available:
        return None
    return min(available, key=lambda w: (round(distance(vector,encyclopedia[w]),12),
               -associations.get(subject,{}).get(w,0)))

def findopposite(word):
    if word not in encyclopedia:
        return None
    return pickword(neg(encyclopedia[word]), exclude=[word])

def analyzeinput(s):
    words = tkz(s)
    entries = contextwords(s)
    if not words or not entries:
        return None,None,[]
    first = words[0]
    kind = ('bool' if first in boolwords else 'object' if first in objectwords
            else 'adjective' if first in adjectivewords else 'statement')
    return kind, entries[0][0], entries[1:]

def respond(s):
    kind,subject,objects = analyzeinput(s)
    if subject is None:
        return '?'
    if kind == 'statement':
        feedback(s)
        if objects:
            word,negative = objects[0]
            return f"{subject} {'not ' if negative else ''}{word}"
    else:
        encyclopedia.setdefault(subject, infer(ratesentence(s)))
    if kind == 'bool' and objects:
        candidates = list(dict.fromkeys(objects))
        if len(candidates) == 1:
            word,negative = candidates[0]
            if word not in encyclopedia:
                encyclopedia[word] = infer(neg(encyclopedia[subject]) if negative else encyclopedia[subject])
            opposite = findopposite(word)
            if opposite and opposite != subject and not negative:
                candidates.append((opposite,False))
            else:
                candidates.append((word,not negative))
        known = [(w,n) for w,n in candidates if w in encyclopedia]
        if not known:
            w,n = candidates[0]
            encyclopedia[w] = infer(neg(encyclopedia[subject]) if n else encyclopedia[subject])
            known = [(w,n)]
        w,n = min(known,key=lambda pair: distance(encyclopedia[subject],
                    neg(encyclopedia[pair[0]]) if pair[1] else encyclopedia[pair[0]]))
        return f"{subject} {'not ' if n else ''}{w}"
    answer = pickword(encyclopedia[subject],exclude=[subject],subject=subject)
    return f'{subject} {answer}' if answer else subject

def save():
    MEMORY_FILE.write_text(json.dumps({'encyclopedia':encyclopedia,'associations':associations},indent=2),encoding='utf-8')

def load():
    if MEMORY_FILE.exists():
        data = json.loads(MEMORY_FILE.read_text(encoding='utf-8'))
        encyclopedia.update(data['encyclopedia'])
        associations.update(data.get('associations',{}))

def main():
    try:
        load()
        print('Coordinate bot | /memory, /word WORD, /save, /exit')
        while True:
            s = input('You: ').strip()
            if s == '/exit':
                break
            if s == '/memory':
                for w,v in encyclopedia.items():
                    print(w, [round(x,3) for x in v[:-1]], 'count:',v[-1])
            elif s.startswith('/word '):
                word = s[6:].strip().lower()
                if word in encyclopedia:
                    for name,value in zip(spectrums,encyclopedia[word]):
                        print(f'{name:12} {value:.3f}')
                else:
                    print('Unknown word')
            elif s == '/save':
                save()
                print('Saved.')
            elif s:
                print('Bot:',respond(s))
    except (EOFError,KeyboardInterrupt):
        pass
    finally:
        save()

if __name__ == '__main__':
    main()
