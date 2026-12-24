package com.civilcraft.items.ability.city;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.items.ability.city.RailPath.Node;
import com.civilcraft.items.ability.city.RailPath.Room;
import org.junit.jupiter.api.Test;

class RailPathTest {
	/** Free over a floor that is so high at each place. */
	private static Room over(java.util.function.DoubleBinaryOperator floor) {
		return (x, y, z) -> y >= floor.applyAsDouble(x, z) - 1e-9;
	}

	private static int lay(RailPath path, double yaw, double pitch, Room room, int most) {
		int laid = 0;
		while (laid < most && path.lay(yaw, pitch, room)) {
			laid++;
		}
		return laid;
	}

	@Test
	void itGoesStraightAheadAtEighteenBlocksASecond() {
		RailPath path = new RailPath(0, 64, 0, 0);
		assertEquals(160, lay(path, 0, 0, over((x, z) -> 64), 160));
		Node end = path.node(path.end());
		assertEquals(144, end.z(), 1e-6);
		assertEquals(64, end.y(), 1e-9);
		assertEquals(18, RailPath.LENGTH * 20, 1e-9);
	}

	@Test
	void itTurnsAFewDegreesAtATime() {
		RailPath path = new RailPath(0, 64, 0, 170);
		double before = 170;
		for (int i = 0; i < 40; i++) {
			assertTrue(path.lay(-100, 0, over((x, z) -> 64)));
			double now = path.node(path.end()).yaw();
			assertTrue(Math.abs(RailPath.wrap(now - before)) <= 6 + 1e-9);
			before = now;
		}
		assertEquals(0, RailPath.wrap(before + 100), 1e-6, "and it took the short way round");
	}

	@Test
	void itClimbsAndFallsGently() {
		RailPath up = new RailPath(0, 64, 0, 0);
		lay(up, 0, -90, (x, y, z) -> true, 60);
		RailPath down = new RailPath(0, 64, 0, 0);
		lay(down, 0, 90, (x, y, z) -> true, 60);
		for (RailPath path : new RailPath[] {up, down}) {
			for (int i = 1; i <= path.end(); i++) {
				double rise = path.node(i).y() - path.node(i - 1).y();
				assertTrue(rise <= 0.9 * Math.tan(Math.toRadians(14.01)) && rise >= -0.9 * Math.tan(Math.toRadians(22.01)));
			}
		}
		assertTrue(up.node(60).y() > 72 && down.node(60).y() < 50);
	}

	@Test
	void lookingALittleDownAtTheTrackKeepsItLevel() {
		assertEquals(0, RailPath.slope(10));
		assertEquals(0, RailPath.slope(-5));
		assertTrue(RailPath.slope(40) < 0 && RailPath.slope(-40) > 0);
	}

	@Test
	void itRisesInTimeForAStepAndStopsAtAWall() {
		RailPath step = new RailPath(0, 64, 0, 0);
		assertEquals(30, lay(step, 0, 0, over((x, z) -> z > 10 ? 65 : 64), 30));
		double steepest = 0;
		for (int i = 1; i <= step.end(); i++) {
			steepest = Math.max(steepest, step.node(i).y() - step.node(i - 1).y());
		}
		assertEquals(65, step.node(step.end()).y(), 1e-9);
		assertTrue(steepest < 0.5, "a ramp and not a jump: " + steepest);
		RailPath wall = new RailPath(0, 64, 0, 0);
		lay(wall, 0, 0, over((x, z) -> z > 10 ? 70 : 64), 30);
		assertTrue(wall.node(wall.end()).z() <= 10 && wall.node(wall.end()).z() > 9);
		assertEquals(64, wall.node(wall.end()).y(), 1e-9, "it does not climb for a wall it cannot get over");
	}

	@Test
	void everyPlaceOfItIsFree() {
		Room hills = over((x, z) -> 64 + Math.floor(4 * Math.sin(z / 9)) + Math.floor(2 * Math.sin(x / 5)));
		RailPath path = new RailPath(0, 65, 0, 0);
		for (int i = 0; i < 160 && path.lay(Math.sin(i / 14.0) * 70, 30, hills); i++) {
			Node node = path.node(path.end());
			assertTrue(hills.free(node.x(), node.y(), node.z()));
		}
		assertTrue(path.end() > 100);
	}

	@Test
	void theCarBrakesAndNeverRunsOverTheEnd() {
		double s = 0, before = 2;
		int ticks = 0;
		while (s < 8 && ticks < 200) {
			double speed = RailPath.speed(8 - s);
			assertTrue(speed <= before + 1e-9);
			before = speed;
			s += speed;
			ticks++;
		}
		assertEquals(8, s, 1e-9);
		assertTrue(ticks < 24);
		assertFalse(RailPath.speed(0) > 0);
	}

	@Test
	void placesBetweenTwoNodesLieOnTheLine() {
		RailPath path = new RailPath(0, 64, 0, 0);
		assertEquals(-0.9, path.at(-1).z(), 1e-9, "before anything is laid it goes straight");
		lay(path, 0, 0, over((x, z) -> 64), 4);
		assertEquals(2.25, path.at(2.5).z(), 1e-9);
		assertEquals(-0.45, path.at(-0.5).z(), 1e-9);
	}
}
