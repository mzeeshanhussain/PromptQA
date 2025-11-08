"""
Similarity and Consistency Calculation Utilities

This module provides functions to calculate text similarity and consistency
scores for comparing LLM responses, useful for evaluating response consistency
across multiple test runs.
"""

from typing import List, Optional
import re
from collections import Counter


def calculate_text_similarity(text1: str, text2: str, method: str = "cosine") -> float:
    """
    Calculate similarity between two text strings.

    Args:
        text1: First text string
        text2: Second text string
        method: Similarity method to use ('cosine', 'jaccard', or 'levenshtein')

    Returns:
        Similarity score between 0.0 and 1.0 (1.0 = identical)

    Example:
        >>> similarity = calculate_text_similarity("Hello world", "Hello there")
        >>> print(f"Similarity: {similarity:.2f}")
    """
    if not text1 or not text2:
        return 0.0

    if text1 == text2:
        return 1.0

    if method == "cosine":
        return _cosine_similarity(text1, text2)
    elif method == "jaccard":
        return _jaccard_similarity(text1, text2)
    elif method == "levenshtein":
        return _levenshtein_similarity(text1, text2)
    else:
        raise ValueError(f"Unknown similarity method: {method}")


def _cosine_similarity(text1: str, text2: str) -> float:
    """
    Calculate cosine similarity between two texts using word vectors.

    Args:
        text1: First text string
        text2: Second text string

    Returns:
        Cosine similarity score (0.0 to 1.0)
    """
    # Tokenize and create word frequency vectors
    words1 = _tokenize(text1)
    words2 = _tokenize(text2)

    # Create vocabulary
    vocab = set(words1) | set(words2)

    if not vocab:
        return 0.0

    # Create frequency vectors
    vec1 = Counter(words1)
    vec2 = Counter(words2)

    # Calculate dot product
    dot_product = sum(vec1[word] * vec2[word] for word in vocab)

    # Calculate magnitudes
    mag1 = sum(vec1[word] ** 2 for word in vocab) ** 0.5
    mag2 = sum(vec2[word] ** 2 for word in vocab) ** 0.5

    if mag1 == 0 or mag2 == 0:
        return 0.0

    # Calculate cosine similarity
    similarity = dot_product / (mag1 * mag2)

    return max(0.0, min(1.0, similarity))  # Clamp to [0, 1]


def _jaccard_similarity(text1: str, text2: str) -> float:
    """
    Calculate Jaccard similarity between two texts.

    Args:
        text1: First text string
        text2: Second text string

    Returns:
        Jaccard similarity score (0.0 to 1.0)
    """
    words1 = set(_tokenize(text1))
    words2 = set(_tokenize(text2))

    if not words1 and not words2:
        return 1.0

    if not words1 or not words2:
        return 0.0

    intersection = words1 & words2
    union = words1 | words2

    return len(intersection) / len(union)


def _levenshtein_similarity(text1: str, text2: str) -> float:
    """
    Calculate normalized Levenshtein similarity between two texts.

    Args:
        text1: First text string
        text2: Second text string

    Returns:
        Similarity score (0.0 to 1.0)
    """
    distance = _levenshtein_distance(text1, text2)
    max_len = max(len(text1), len(text2))

    if max_len == 0:
        return 1.0

    similarity = 1.0 - (distance / max_len)
    return max(0.0, similarity)


def _levenshtein_distance(s1: str, s2: str) -> int:
    """
    Calculate Levenshtein distance between two strings.

    Args:
        s1: First string
        s2: Second string

    Returns:
        Edit distance (integer)
    """
    if len(s1) < len(s2):
        return _levenshtein_distance(s2, s1)

    if len(s2) == 0:
        return len(s1)

    previous_row = range(len(s2) + 1)

    for i, c1 in enumerate(s1):
        current_row = [i + 1]
        for j, c2 in enumerate(s2):
            # Cost of insertions, deletions, or substitutions
            insertions = previous_row[j + 1] + 1
            deletions = current_row[j] + 1
            substitutions = previous_row[j] + (c1 != c2)
            current_row.append(min(insertions, deletions, substitutions))
        previous_row = current_row

    return previous_row[-1]


def _tokenize(text: str) -> List[str]:
    """
    Tokenize text into words.

    Args:
        text: Input text string

    Returns:
        List of lowercase words
    """
    # Convert to lowercase and split on non-word characters
    text = text.lower()
    words = re.findall(r'\b\w+\b', text)
    return words


def calculate_consistency_score(responses: List[str], method: str = "cosine") -> float:
    """
    Calculate consistency score across multiple responses.

    The consistency score measures how similar all responses are to each other.
    A score of 1.0 means all responses are identical, while a score near 0.0
    means responses are very different.

    Args:
        responses: List of response text strings
        method: Similarity method ('cosine', 'jaccard', or 'levenshtein')

    Returns:
        Consistency score between 0.0 and 1.0

    Example:
        >>> responses = [
        ...     "The sky is blue",
        ...     "The sky appears blue",
        ...     "Blue is the color of the sky"
        ... ]
        >>> consistency = calculate_consistency_score(responses)
        >>> print(f"Consistency: {consistency:.2f}")
    """
    if not responses:
        return 0.0

    if len(responses) == 1:
        return 1.0

    # Calculate pairwise similarities
    similarities = []
    n = len(responses)

    for i in range(n):
        for j in range(i + 1, n):
            similarity = calculate_text_similarity(responses[i], responses[j], method)
            similarities.append(similarity)

    # Return average similarity
    if not similarities:
        return 0.0

    return sum(similarities) / len(similarities)


def calculate_diversity_score(responses: List[str], method: str = "cosine") -> float:
    """
    Calculate diversity score across multiple responses.

    The diversity score is the inverse of consistency - it measures how
    different the responses are from each other. A score of 1.0 means all
    responses are completely different, while 0.0 means they're identical.

    Args:
        responses: List of response text strings
        method: Similarity method ('cosine', 'jaccard', or 'levenshtein')

    Returns:
        Diversity score between 0.0 and 1.0

    Example:
        >>> responses = [
        ...     "The sky is blue",
        ...     "Cats are animals",
        ...     "Water is wet"
        ... ]
        >>> diversity = calculate_diversity_score(responses)
        >>> print(f"Diversity: {diversity:.2f}")
    """
    consistency = calculate_consistency_score(responses, method)
    return 1.0 - consistency


def calculate_response_similarity_matrix(responses: List[str], method: str = "cosine") -> List[List[float]]:
    """
    Calculate pairwise similarity matrix for all responses.

    Args:
        responses: List of response text strings
        method: Similarity method to use

    Returns:
        2D list containing similarity scores between all pairs

    Example:
        >>> responses = ["Hello world", "Hello there", "Goodbye world"]
        >>> matrix = calculate_response_similarity_matrix(responses)
        >>> for row in matrix:
        ...     print([f"{s:.2f}" for s in row])
    """
    n = len(responses)
    matrix = [[0.0 for _ in range(n)] for _ in range(n)]

    for i in range(n):
        for j in range(n):
            if i == j:
                matrix[i][j] = 1.0
            elif i < j:
                similarity = calculate_text_similarity(responses[i], responses[j], method)
                matrix[i][j] = similarity
                matrix[j][i] = similarity  # Symmetric

    return matrix


def find_most_similar_pair(responses: List[str], method: str = "cosine") -> tuple[int, int, float]:
    """
    Find the most similar pair of responses.

    Args:
        responses: List of response text strings
        method: Similarity method to use

    Returns:
        Tuple of (index1, index2, similarity_score)

    Example:
        >>> responses = ["A", "B", "A is similar"]
        >>> idx1, idx2, score = find_most_similar_pair(responses)
        >>> print(f"Most similar: responses[{idx1}] and responses[{idx2}] (score: {score:.2f})")
    """
    if len(responses) < 2:
        return (0, 0, 0.0)

    max_similarity = -1.0
    best_pair = (0, 1)

    for i in range(len(responses)):
        for j in range(i + 1, len(responses)):
            similarity = calculate_text_similarity(responses[i], responses[j], method)
            if similarity > max_similarity:
                max_similarity = similarity
                best_pair = (i, j)

    return (best_pair[0], best_pair[1], max_similarity)


def find_most_different_pair(responses: List[str], method: str = "cosine") -> tuple[int, int, float]:
    """
    Find the most different pair of responses.

    Args:
        responses: List of response text strings
        method: Similarity method to use

    Returns:
        Tuple of (index1, index2, similarity_score)

    Example:
        >>> responses = ["A", "B", "A is similar"]
        >>> idx1, idx2, score = find_most_different_pair(responses)
        >>> print(f"Most different: responses[{idx1}] and responses[{idx2}] (score: {score:.2f})")
    """
    if len(responses) < 2:
        return (0, 0, 0.0)

    min_similarity = 2.0
    worst_pair = (0, 1)

    for i in range(len(responses)):
        for j in range(i + 1, len(responses)):
            similarity = calculate_text_similarity(responses[i], responses[j], method)
            if similarity < min_similarity:
                min_similarity = similarity
                worst_pair = (i, j)

    return (worst_pair[0], worst_pair[1], min_similarity)


def calculate_average_similarity_to_reference(
    responses: List[str],
    reference: str,
    method: str = "cosine"
) -> float:
    """
    Calculate average similarity of all responses to a reference text.

    Args:
        responses: List of response text strings
        reference: Reference text to compare against
        method: Similarity method to use

    Returns:
        Average similarity score (0.0 to 1.0)

    Example:
        >>> responses = ["The sky is blue", "The sky is azure", "Sky appears blue"]
        >>> reference = "The sky is blue"
        >>> avg_sim = calculate_average_similarity_to_reference(responses, reference)
        >>> print(f"Average similarity to reference: {avg_sim:.2f}")
    """
    if not responses:
        return 0.0

    similarities = [
        calculate_text_similarity(response, reference, method)
        for response in responses
    ]

    return sum(similarities) / len(similarities)
