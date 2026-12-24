package com.civilcraft.world.capitol.rail;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

class TrackTest {
	@Test
	void theWayIsOneSmoothLoop() {
		Track.Point last = Track.at(0);
		for (double s = 0.25; s <= Track.LENGTH; s += 0.25) {
			Track.Point p = Track.at(s);
			double flat = Math.hypot(p.x() - last.x(), p.z() - last.z());
			assertTrue(flat > 0.2 && flat < 0.26, "a jump at " + s);
			assertTrue(Math.abs(p.y() - last.y()) < 0.05, "a step at " + s);
			double heading = Math.atan2(p.z() - last.z(), p.x() - last.x());
			assertEquals(1, Math.cos(heading - p.heading()), 0.001, "looks the wrong way at " + s);
			last = p;
		}
		assertEquals(0, Math.hypot(last.x(), last.z()), 0.3);
	}

	@Test
	void theTwoHalvesCrossInTheHallNineBlocksApart() {
		assertEquals(12, Track.at(0).y(), 1e-6);
		assertEquals(21, Track.at(Track.HALF).y(), 1e-6);
		assertEquals(0, Math.hypot(Track.at(Track.HALF).x(), Track.at(Track.HALF).z()), 1e-6);
	}

	@Test
	void trainsNeverJumpAndStandAtEveryStop() {
		double last = Track.state(0).s();
		int[] stood = new int[Track.STOPS.size()];
		for (int t = 0; t < Track.ROUND; t++) {
			Track.State now = Track.state(t);
			double moved = now.s() - last;
			assertTrue(moved > -1e-9 && moved < 0.53, "moved " + moved + " at " + t);
			if (now.standing()) {
				stood[now.stop()]++;
				assertEquals(Track.STOPS.get(now.stop()).at(), now.s(), 1e-6);
			}
			last = now.s();
		}
		for (int n : stood) {
			assertEquals(Track.WAIT, n);
		}
		assertTrue(Track.LENGTH - last < 0.1, "the round ends where it began");
	}

	@Test
	void twoTrainsMeetInTheHallAndEveryStopIsServedInTurn() {
		assertEquals(0, Track.next(0, 0, 2));
		assertEquals(0, Track.next(4, 0, 2));
		for (int stop = 0; stop < Track.STOPS.size(); stop++) {
			for (int t = 0; t < Track.ROUND; t += 7) {
				assertTrue(Track.next(stop, t, 4) <= Track.ROUND / 4 + 1);
			}
		}
	}
}
