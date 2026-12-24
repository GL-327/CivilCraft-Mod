package com.civilcraft.items.ability.city;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;

import com.civilcraft.items.ability.city.StarPicks.Mark;
import java.util.List;
import java.util.UUID;
import org.junit.jupiter.api.Test;

class StarPicksTest {
	private static final UUID A = new UUID(0, 1);
	private static final UUID B = new UUID(0, 2);
	private static final UUID C = new UUID(0, 3);

	@Test
	void theNearestIsFirstAndEverybodyGetsOneBeforeAnybodyGetsTwo() {
		StarPicks picks = new StarPicks();
		List<Mark> near = List.of(new Mark(A, 7), new Mark(B, 3), new Mark(C, 5));
		assertEquals(B, picks.next(near));
		assertEquals(C, picks.next(near));
		assertEquals(A, picks.next(near));
		assertEquals(B, picks.next(near));
	}

	@Test
	void thereAreSixAndNoMore() {
		StarPicks picks = new StarPicks();
		List<Mark> near = List.of(new Mark(A, 7));
		for (int i = 0; i < StarPicks.STARS; i++) {
			assertNotNull(picks.next(near));
		}
		assertNull(picks.next(near));
		assertEquals(0, picks.left());
	}

	@Test
	void aStarWaitsWhenNobodyIsNear() {
		StarPicks picks = new StarPicks();
		assertNull(picks.next(List.of()));
		assertEquals(StarPicks.STARS, picks.left());
	}

	@Test
	void somebodyWhoComesLateIsServedNext() {
		StarPicks picks = new StarPicks();
		picks.next(List.of(new Mark(A, 1)));
		assertEquals(B, picks.next(List.of(new Mark(A, 1), new Mark(B, 9))));
	}
}
