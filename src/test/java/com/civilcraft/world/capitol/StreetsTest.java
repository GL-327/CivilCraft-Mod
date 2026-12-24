package com.civilcraft.world.capitol;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import net.minecraft.world.phys.Vec3;
import org.junit.jupiter.api.Test;

class StreetsTest {
	private static Vec3 p(double x, double z) {
		return new Vec3(x, 64, z);
	}

	private static final Streets LINE = new Streets(List.of(List.of(p(0, 0), p(0, 9), p(93, 9), p(93, -18), p(115, -18), p(115, -33))));
	/** A square with a short cut across it and a street of its own far away. */
	private static final Streets TOWN = new Streets(List.of(List.of(p(0, 0), p(60, 0), p(60, 60), p(0, 60), p(0, 0)), List.of(p(0, 0), p(60, 60)),
		List.of(p(500, 0), p(540, 0))));

	@Test
	void theArrowLeadsCornerByCorner() {
		assertEquals(p(0, 9), LINE.next(p(0, 0), p(94, 10)));
		assertEquals(p(93, 9), LINE.next(p(0, 12), p(94, -20)));
		assertEquals(p(93, 9), LINE.next(p(40, 9), p(93, -18)));
		assertEquals(p(94, -10), LINE.next(p(93, 8), p(94, -10)));
		assertEquals(p(93, -18), LINE.next(p(115, -18), p(5, 9)));
		assertEquals(p(93, 9), LINE.next(p(93, -18), p(5, 9)));
	}

	@Test
	void theArrowGoesStraightToAPlaceThatIsCloseOrOffTheStreets() {
		assertEquals(p(95, 12), LINE.next(p(90, 9), p(95, 12)));
		assertEquals(p(45, -37), LINE.next(p(44, 8), p(45, -37)));
		assertEquals(p(7, 7), new Streets(List.of()).next(p(0, 0), p(7, 7)));
	}

	@Test
	void somebodyOffTheStreetsIsSentBackToThem() {
		Vec3 back = LINE.next(p(-45, -4), p(94, 10));
		assertEquals(0, back.x, 0.001);
		assertEquals(0, back.z, 0.001);
		assertEquals(p(94, 10), LINE.next(p(94, 40), p(94, 10)));
		assertEquals(p(70, 9), LINE.next(p(70, 40), p(94, 10)));
	}

	@Test
	void theShortestWayIsTaken() {
		assertEquals(p(60, 60), TOWN.next(p(0, 0), p(60, 75)));
		assertEquals(p(60, 0), TOWN.next(p(30, 0), p(60, 40)));
		assertEquals(Math.hypot(60, 60), TOWN.distance(p(0, 0), p(60, 60)), 0.001);
		// Three blocks to the street, 60 along it to the corner, across and five up again.
		assertEquals(3 + Math.hypot(60, 60) + 60 - 55, TOWN.distance(p(-3, 0), p(60, 55)), 0.001);
	}

	@Test
	void aPlaceNoStreetLeadsToIsPointedAtItself() {
		assertEquals(p(520, 3), TOWN.next(p(10, 0), p(520, 3)));
		assertEquals(-1, TOWN.distance(p(10, 0), p(520, 0)));
	}
}
