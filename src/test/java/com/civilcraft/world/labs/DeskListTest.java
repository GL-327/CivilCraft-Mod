package com.civilcraft.world.labs;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import java.util.Set;
import java.util.function.Function;
import org.junit.jupiter.api.Test;

/** What a desk lists: a fixed list exactly, otherwise every copy on a line and those off the lines once open. */
class DeskListTest {
	private static final List<String> ALL = List.of("A1", "B1", "1.5", "A2", "103.5", "BOTTOM");
	private static final Set<String> OFF = Set.of("1.5", "103.5");

	@Test
	void aFixedListGivesOnlyItsCopies() {
		assertEquals(List.of("1.5"), DeskList.listed(ALL, List.of("1.5"), Function.identity(), OFF::contains, copy -> false));
		assertEquals(List.of("A2", "A1"), DeskList.listed(ALL, List.of("A2", "nowhere", "A1"), Function.identity(), OFF::contains, copy -> false));
	}

	@Test
	void theFileShowsTheLinesAndOnlyTheOpenCopiesOffThem() {
		assertEquals(List.of("A1", "B1", "A2", "BOTTOM"), DeskList.listed(ALL, null, Function.identity(), OFF::contains, copy -> false));
		assertEquals(List.of("A1", "B1", "A2", "103.5", "BOTTOM"), DeskList.listed(ALL, null, Function.identity(), OFF::contains, "103.5"::equals));
	}
}
