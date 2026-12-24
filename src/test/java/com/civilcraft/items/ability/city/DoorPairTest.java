package com.civilcraft.items.ability.city;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.items.ability.city.DoorPair.Answer;
import java.util.List;
import org.junit.jupiter.api.Test;

class DoorPairTest {
	@Test
	void theFirstDoorWaitsAMinuteForTheSecond() {
		DoorPair pair = new DoorPair();
		assertEquals(Answer.YES, pair.second(DoorPair.WAIT - 1, 20));
		assertEquals(Answer.LATE, pair.second(DoorPair.WAIT, 20));
		assertEquals(0, pair.left(DoorPair.WAIT + 5));
	}

	@Test
	void theSecondDoorIsNeitherTooFarNorOnTopOfTheFirst() {
		DoorPair pair = new DoorPair();
		assertEquals(Answer.YES, pair.second(10, 96));
		assertEquals(Answer.TOO_FAR, pair.second(10, 96.1));
		assertEquals(Answer.TOO_NEAR, pair.second(10, 1));
	}

	@Test
	void bothStayOpenForAMinuteFromTheSecond() {
		DoorPair pair = new DoorPair();
		pair.open(900);
		assertTrue(pair.isOpen());
		assertEquals(DoorPair.OPEN, pair.left(900));
		assertEquals(1, pair.left(900 + DoorPair.OPEN - 1));
		assertEquals(Answer.LATE, pair.second(901, 20));
	}

	@Test
	void onlySomebodyWhoWalksIntoTheDoorGoesThrough() {
		assertTrue(DoorPair.enters(0.31, 0, 0, 1));
		assertTrue(DoorPair.enters(0.4, 0.3, 0.5, 0.6));
		assertFalse(DoorPair.enters(0.31, 0, 0, 0), "walks along the wall");
		assertFalse(DoorPair.enters(0.31, 0, 0, -1), "has just come out");
		assertFalse(DoorPair.enters(0.6, 0, 0, 1), "stands in front of it");
		assertFalse(DoorPair.enters(0.31, 0.7, 0, 1), "is beside it");
		assertFalse(DoorPair.enters(0.31, 0, 1.2, 1), "jumps over it");
	}

	@Test
	void whoComesOutOfTheOtherDoorIsNotSentBackByIt() {
		// They stand 0.6 in front of the wall and look away from it.
		assertFalse(DoorPair.enters(0.6, 0, 0, -1));
	}

	@Test
	void straightInIsStraightOut() {
		// In: the wall looks south (0), so somebody walks north (180). Out: the wall looks east (-90).
		assertEquals(-90, DoorPair.turned(180, 0, -90), 1e-4);
		// The same wall on both sides turns them round.
		assertEquals(0, DoorPair.turned(180, 0, 0), 1e-4);
		// Ten degrees to one side stays ten degrees to that side.
		assertEquals(-80, DoorPair.turned(-170, 0, -90), 1e-4);
	}

	@Test
	void theLinesFollowOneAnotherAndStayRoundTheDoor() {
		List<DoorSketch.Stroke> strokes = DoorSketch.strokes(true);
		for (int i = 0; i < strokes.size(); i++) {
			DoorSketch.Stroke stroke = strokes.get(i);
			if (i > 0) {
				DoorSketch.Stroke before = strokes.get(i - 1);
				assertEquals(before.start() + before.ticks(), stroke.start());
			}
			assertTrue(Math.max(Math.abs(stroke.x0()), Math.abs(stroke.x1())) < 0.75);
			assertTrue(Math.min(stroke.y0(), stroke.y1()) >= 0 && Math.max(stroke.y0(), stroke.y1()) < 2.6);
		}
		assertTrue(DoorSketch.ticks(strokes) <= 30, "a door takes no longer than a second and a half");
	}

	@Test
	void theGableIsLeftOutWhereTheWallEnds() {
		assertTrue(DoorSketch.strokes(false).stream().noneMatch(DoorSketch.Stroke::over));
		assertEquals(2, DoorSketch.strokes(true).stream().filter(DoorSketch.Stroke::over).count());
	}
}
