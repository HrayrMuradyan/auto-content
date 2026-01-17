def test_for_long_words(words, threshold=20):
    return any(len(word) > threshold for word in words)


def test_response(response, words_limit = [40, 60], deviation_percentage = 0.3, word_char_threshold=20):
    issues = []
    response_splitted = response.split(" ")
    n_words = len(response_splitted)
    
    if (n_words <= words_limit[0] * (1 - deviation_percentage)) or (n_words >= words_limit[1] * (1 + deviation_percentage)):
        issues.append({
            "WORD_LIMIT": n_words
        })

    if test_for_long_words(words=response_splitted, threshold=word_char_threshold):
        issues.append({
            "LONG_WORDS": max([len(word) for word in response_splitted])
        })

    # If no issues found, return empty, else the issue list
    return issues