package com.civilcraft.bedrock;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

class ConeTest {
	private static double length(double[] v) {
		return Math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2]);
	}

	@Test
	void anglesBetweenDirections() {
		assertEquals(0, Cone.angle(0, 0, 1, 0, 0, 5), 1e-9);
		assertEquals(90, Cone.angle(1, 0, 0, 0, 0, 1), 1e-9);
		assertEquals(180, Cone.angle(1, 0, 0, -3, 0, 0), 1e-9);
		assertEquals(45, Cone.angle(0, 0, 1, 1, 0, 1), 1e-9);
	}

	@Test
	void noLengthIsFarFromEverything() {
		assertEquals(180, Cone.angle(0, 0, 0, 1, 0, 0));
		assertFalse(Cone.inside(0, 0, 0, 1, 0, 0, 12));
	}

	@Test
	void insideMeansWithinTheHalfAngle() {
		double off = Math.toRadians(10);
		assertTrue(Cone.inside(0, 0, 1, Math.sin(off), 0, Math.cos(off), 12));
		assertFalse(Cone.inside(0, 0, 1, Math.sin(off), 0, Math.cos(off), 9));
	}

	@Test
	void theConeAgainstAPlayerIsHalfAsWide() {
		assertEquals(12, Cone.half(12, false, 0.5));
		assertEquals(6, Cone.half(12, true, 0.5));
		assertEquals(3.5, Cone.half(7, true, 0.5));
	}

	@Test
	void aShotOutsideTheNarrowConeAgainstAPlayerIsInsideTheWideOneAgainstAMob() {
		double off = Math.toRadians(8);
		assertTrue(Cone.inside(0, 0, 1, Math.sin(off), 0, Math.cos(off), Cone.half(12, false, 0.5)));
		assertFalse(Cone.inside(0, 0, 1, Math.sin(off), 0, Math.cos(off), Cone.half(12, true, 0.5)));
	}

	@Test
	void bendingTurnsNoMoreThanTheLimitAndKeepsTheSpeed() {
		double[] turned = Cone.bend(0, 0, 3, 10, 0, 0, 1.5);
		assertEquals(1.5, Cone.angle(0, 0, 3, turned[0], turned[1], turned[2]), 1e-6);
		assertEquals(3, length(turned), 1e-9);
		assertTrue(turned[0] > 0);
		assertEquals(0, turned[1], 1e-12);
	}

	@Test
	void bendingTowardATargetInsideTheLimitPointsAtIt() {
		double[] turned = Cone.bend(0, 0, 2, 1, 0, 100, 5);
		assertEquals(0, Cone.angle(1, 0, 100, turned[0], turned[1], turned[2]), 1e-6);
		assertEquals(2, length(turned), 1e-9);
	}

	@Test
	void bendingTowardWhereItAlreadyGoesChangesNothing() {
		double[] turned = Cone.bend(1, 2, 3, 2, 4, 6, 3);
		assertEquals(1, turned[0], 1e-9);
		assertEquals(2, turned[1], 1e-9);
		assertEquals(3, turned[2], 1e-9);
	}

	@Test
	void bendingNeverMovesAwayFromTheTarget() {
		double[] v = {0, 0, 1};
		double before = Cone.angle(v[0], v[1], v[2], 3, 1, 4);
		for (int i = 0; i < 30; i++) {
			v = Cone.bend(v[0], v[1], v[2], 3, 1, 4, 1.5);
			double now = Cone.angle(v[0], v[1], v[2], 3, 1, 4);
			assertTrue(now <= before + 1e-9);
			before = now;
		}
		assertEquals(0, before, 1e-6);
	}

	@Test
	void noTurnWithNoSpeedNoTargetOrNoLimit() {
		assertEquals(0, length(Cone.bend(0, 0, 0, 1, 0, 0, 5)), 1e-12);
		assertEquals(1, Cone.bend(0, 0, 1, 0, 0, 0, 5)[2], 1e-12);
		assertEquals(0, Cone.bend(0, 0, 1, 1, 0, 0, 0)[0], 1e-12);
	}

	@Test
	void aTargetStraightBehindLeavesTheShotAlone() {
		double[] turned = Cone.bend(0, 0, 1, 0, 0, -1, 2);
		assertEquals(1, turned[2], 1e-9);
	}
}
