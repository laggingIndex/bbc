import random
import string


# Each example teaches the chatbot which word to answer with
examples = [
    ('how are you', 'curious'),
    ('how are you today', 'curious'),
    ('hello', 'hello'),
    ('hi', 'hello'),
    ('hey', 'hello'),
    ('whats up', 'hello'),

    ('who is sahur', 'sahur'),
    ('what is sahur', 'sahur'),
    ('bye', 'goodbye'),
    ('goodbye', 'goodbye'),
    ('see you later', 'goodbye'),
    ('have a good one', 'goodbye')
]

answer_words = ['curious', 'hello', 'sahur', 'goodbye']
word_vectors = []
answer_vectors = []
vector_size = 4

def tokenize(message):
    message = message.lower()
    for symbol in string.punctuation:
        if symbol != "'":
            message = message.replace(symbol, ' ')
    return message.split()

def random_vector():
    vector = []
    for i in range(vector_size):
        vector.append(random.randint(1, 10) / 10)
    return vector

def get_word_vector(word):
    for saved_word, vector in word_vectors:
        if saved_word == word:
            return vector

    vector = random_vector()
    word_vectors.append((word, vector))
    return vector

def average_input(tokens):
    average = [0.0] * vector_size
    if len(tokens) == 0:
        return average

    for word in tokens:
        vector = get_word_vector(word)
        for i in range(vector_size):
            average[i] += vector[i]

    for i in range(vector_size):
        average[i] /= len(tokens)
    return average

def closest_word(vector):
    best_word = None
    best_distance = None
    for word, answer_vector in answer_vectors:
        distance = 0
        for i in range(vector_size):
            distance += (vector[i] - answer_vector[i]) ** 2
        if best_distance is None or distance < best_distance:
            best_word = word
            best_distance = distance
    return best_word

def train():
    for epoch in range(300):
        total_loss = 0
        for message, correct_word in examples:
            tokens = tokenize(message)
            prediction = average_input(tokens)

            for word, vector in answer_vectors:
                if word == correct_word:
                    target = vector
                    break
            
            error = []
            for i in range(vector_size):
                difference = prediction[i] - target[i]
                error.append(difference)
                total_loss += difference ** 2

            # Move the input word vectors toward the correct answer vector.
            for word in tokens:
                vector = get_word_vector(word)
                for i in range(vector_size):
                    vector[i] -= 0.1 * 2 * error[i] / len(tokens)

        if epoch == 0 or epoch == 299:
            print('Epoch', epoch + 1, 'loss:', round(total_loss, 4))

def respond(message):
    tokens = tokenize(message)
    if len(tokens) ==0:
        return 'Please type something.'
    input_vector = average_input(tokens)
    return closest_word(input_vector)

def main():
    random.seed(1)
    for word in answer_words:
        answer_vectors.append((word, random_vector()))

    train()
    print("Agent: Type a message. Type 'quit' to leave.")
    while True:
        try:
            message = input('You: ')
        except (EOFError, KeyboardInterrupt):
            print()
            break

        if tokenize(message) in (['quit'], ['exit']):
            break
        print('Agent:', respond(message))


if __name__ == '__main__':
    main()
