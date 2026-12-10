"""Immediate checks for the function contracts in the exercise notebook."""
import numpy as np
from .reference_results import reference_result


def _binary_mask(value, shape):
    assert isinstance(value, np.ndarray), 'Return a NumPy array.'
    assert value.shape == shape, 'Keep the input image height and width.'
    assert value.dtype == np.uint8, 'Return a uint8 mask.'
    assert np.all((value == 0) | (value == 255)), 'Binary mask values must be 0 or 255.'


def _display(title, expected, actual):
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 2, figsize=(8, 3))
    for axis, value, label in zip(axes, (expected, actual), ('Expected result', 'Your result')):
        axis.imshow(value, cmap='gray'); axis.set_title(label); axis.axis('off')
    fig.suptitle(title); fig.tight_layout()


def check_make_colored_mask(function, show=False):
    for i in range(4):
        image = reference_result(f'color_input_{i}')
        saturation, value = map(int, reference_result(f'color_params_{i}'))
        expected = reference_result(f'color_expected_{i}')
        actual = function(image.copy(), saturation, value)
        _binary_mask(actual, image.shape[:2])
        assert np.array_equal(actual, expected), 'Keep every hue and apply both supplied HSV thresholds inclusively.'
        if show and i == 0:
            _display('Color mask', expected, actual)
    actual = function(reference_result('color_input_0'))
    _binary_mask(actual, reference_result('color_expected_0').shape)
    assert np.array_equal(actual, reference_result('color_expected_0')), 'Check default thresholds.'
    print('✓ all-color mask')


def check_clean_colored_mask(function, show=False):
    for i in range(5):
        mask = reference_result(f'clean_input_{i}')
        size = int(reference_result(f'clean_size_{i}'))
        actual = function(mask.copy(), size)
        expected = reference_result(f'clean_expected_{i}')
        _binary_mask(actual, mask.shape)
        assert np.array_equal(actual, expected), (
            'Apply OPEN then CLOSE with an elliptical kernel of the supplied size; preserve empty and full masks.')
        if show and i == 0:
            _display('Morphology', expected, actual)
    print('✓ mask morphology')


def check_extract_colored_components(function, show=False):
    for i in range(4):
        mask = reference_result(f'components_input_{i}')
        area = int(reference_result(f'components_area_{i}'))
        actual = function(mask.copy(), area)
        expected = reference_result(f'components_expected_{i}')
        assert isinstance(actual, list), 'Return a list of component masks.'
        assert len(actual) == len(expected), 'Keep areas >= min_area; exclude background and small regions.'
        for item, target in zip(actual, expected):
            _binary_mask(item, mask.shape)
            assert np.array_equal(item, target), (
                'Return each complete 8-connected region; sort by centroid u, then v.')
        if show and i == 0:
            _display('Components', np.maximum.reduce(expected), np.maximum.reduce(actual))
    print('✓ multiple connected objects')


def check_associate_detections(function, show=False):
    cases = [
        ({4: [0, 0, .5], 9: [.4, 0, .5]}, [[.39, .01, .5], [.02, 0, .5], [1, 1, 1]], .10, [9, 4, None]),
        ({4: [0, 0, .5]}, [[.03, 0, .5], [.01, 0, .5]], .10, [None, 4]),
        ({4: [0, 0, .5]}, [[.05, 0, .5]], .01, [None]),
        ({4: [0, 0, 0]}, [[.10, 0, 0]], .10, [4]),
        ({4: [0, 0, .5]}, [], .10, []),
        ({}, [[0, 0, .5]], .10, [None]),
    ]
    for previous, current, distance, expected in cases:
        previous = {key: np.array(value, dtype=float) for key, value in previous.items()}
        current = [np.array(value, dtype=float) for value in current]
        actual = function(previous, current, distance)
        assert isinstance(actual, list) and len(actual) == len(current), 'Return one list entry per detection.'
        assert all(v is None or isinstance(v, (int, np.integer)) and not isinstance(v, bool)
                   for v in actual), 'Each assignment must be an integer track ID or None.'
        assert actual == expected, 'Match nearest pairs first, respect max_distance, and use each track once.'
    if show:
        print('Expected result:', expected)
        print('Your result:', actual)
    print('✓ unique world-frame track association')


def check_written_response(text, min_length):
    assert isinstance(text, str), 'Write your response as a string.'
    assert 'todo' not in text.lower() and 'hint:' not in text.lower(), 'Replace the TODO and hint with your own response.'
    assert len(text.strip()) >= min_length, 'Write 2–3 useful sentences.'
    print(text)


def run_scan_checks(make_colored_mask, clean_colored_mask,
                    extract_colored_components, associate_detections, show=False):
    check_make_colored_mask(make_colored_mask, show)
    check_clean_colored_mask(clean_colored_mask, show)
    check_extract_colored_components(extract_colored_components, show)
    check_associate_detections(associate_detections, show)
    print('All exercise checks passed.')
