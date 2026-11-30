import pytest

from cortex_core import RepeatWatch

_NAMES = (
    "`get_events_by_category_and_time_and_owner`",
    "`get_events_by_category_and_time_and_priority`",
    "`get_events_by_category_and_time_and_importance`",
    "`get_events_by_category_and_time_and_type`",
    "`get_events_by_category_and_time_and_user`",
)
_BLOCK = "".join(f"{name}, " for name in _NAMES)
_ITEM = "the choir meets on the first Tuesday"


def test_a_block_of_five_items_three_times_on_one_line_is_a_repeat() -> None:
    watch = RepeatWatch("Set an alarm for 7 tomorrow morning.")
    assert not watch.feed("I can use `add_event`, `get_events`, " + _BLOCK * 2 + _BLOCK[:-2])
    assert not watch.feed(",")
    assert watch.feed(" ")


@pytest.mark.parametrize("size", [1, 2, 3, 4])
def test_a_block_of_one_to_four_items_three_times_is_a_repeat(size: int) -> None:
    watch = RepeatWatch("who sings?")
    block = "".join(f"{name}, " for name in _NAMES[:size])
    assert not watch.feed(block * 2 + block[:-2])
    assert watch.feed(", ")


def test_a_block_of_six_items_is_no_repeat() -> None:
    watch = RepeatWatch("who sings?")
    assert not watch.feed((_BLOCK + "`get_events_by_category_and_time`, ") * 3)


def test_a_list_of_distinct_names_never_repeats() -> None:
    watch = RepeatWatch("Which tools can you use?")
    names = "".join(f"`get_events_by_category_and_field_{n}`, " for n in range(200))
    assert not watch.feed(names)


def test_a_list_the_message_asks_for_three_times_runs_to_its_end() -> None:
    watch = RepeatWatch("Write red apples and green pears three times, separated by commas.")
    assert not watch.feed("red apples and green pears, " * 3 + "done.\n")


def test_a_counted_list_still_ends_one_copy_past_its_count() -> None:
    watch = RepeatWatch("Write your answer three times, separated by commas.")
    assert not watch.feed(f"{_ITEM}, " * 3)
    assert watch.feed(f"{_ITEM}, ")


def test_items_the_message_holds_may_come_back_any_number_of_times() -> None:
    watch = RepeatWatch(f"Write '{_ITEM}' in a row, as often as fits.")
    assert not watch.feed(f"{_ITEM}, " * 30)


def test_a_table_row_of_short_cells_never_repeats() -> None:
    watch = RepeatWatch("Make me a weekly plan.")
    assert not watch.feed("| Mon, Tue, Wed, Mon, Tue, Wed, Mon, Tue, Wed, Mon, Tue, Wed |")


def test_a_number_series_never_repeats() -> None:
    watch = RepeatWatch("Write one third to many places, a few times over.")
    assert not watch.feed("0.333333333333333333333, " * 10)


def test_a_line_break_starts_the_items_again() -> None:
    watch = RepeatWatch("who sings?")
    assert not watch.feed(f"{_ITEM}, {_ITEM}, \n{_ITEM}, {_ITEM}, ")
    assert watch.feed(f"{_ITEM}, ")


def test_an_item_not_yet_followed_by_a_separator_is_not_read() -> None:
    watch = RepeatWatch("who sings?")
    assert not watch.feed(f"{_ITEM}, {_ITEM}, {_ITEM}")
    assert watch.feed(", ")


def test_items_split_by_a_comma_without_a_space_are_one_item() -> None:
    watch = RepeatWatch("who sings?")
    assert not watch.feed(f"{_ITEM},{_ITEM},{_ITEM},{_ITEM}, ")


def test_blank_items_do_not_separate_copies() -> None:
    watch = RepeatWatch("who sings?")
    assert watch.feed(f"{_ITEM}, , {_ITEM},  , {_ITEM}, ")


def test_lines_of_items_repeated_still_end_at_the_line_watch() -> None:
    watch = RepeatWatch("who sings?")
    row = "`get_events`, `add_event`, `get_events_by_category_and_time`"
    assert not watch.feed(f"{row}\n{row}\n")
    assert watch.feed(f"{row}\n")


def test_an_item_of_nineteen_characters_never_repeats() -> None:
    watch = RepeatWatch("who sings?")
    assert not watch.feed(f"{'a' * 19}, " * 5)


def test_an_item_of_twenty_characters_repeats() -> None:
    watch = RepeatWatch("who sings?")
    assert watch.feed(f"{'a' * 20}, " * 3)


def test_items_that_repeat_in_the_piece_that_ends_their_line_still_repeat() -> None:
    watch = RepeatWatch("who sings?")
    assert watch.feed(f"{_ITEM}, " * 3 + "\nDone.\n")
