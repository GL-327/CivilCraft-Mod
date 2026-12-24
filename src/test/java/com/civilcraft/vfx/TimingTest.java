package com.civilcraft.vfx;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.List;
import org.junit.jupiter.api.Test;

class TimingTest {
	@Test
	void swingFramesGrowThenThinAndNeverGoBackwards() {
		for (int steps = 2; steps <= 8; steps++) {
			int last = -1;
			for (int tick = 0; tick <= steps + 1 + Timing.SWING_FRAMES; tick++) {
				int frame = Timing.swingFrame(tick, steps);
				assertTrue(frame >= last, "steps " + steps + " tick " + tick);
				assertTrue(frame >= 0 && frame < Timing.SWING_FRAMES);
				last = frame;
			}
			assertEquals(Timing.SWING_FRAMES - 1, last);
			assertTrue(Timing.swingFrame(steps, steps) < Timing.SWING_GROW, "still the full crescent on the last blade step");
			assertEquals(Timing.SWING_GROW, Timing.swingFrame(steps + 1, steps), "after-line starts the tick after");
		}
		assertEquals(4, Timing.swingFrame(4, 4));
	}

	@Test
	void swingSpriteSizePutsTheArcAtTheRadius() {
		float size = Timing.swingSize(3);
		assertEquals(3, size * Timing.SWING_ARC_PIXELS / 32, 1e-4);
	}

	@Test
	void frontDelayInvertsTheEaseOutCurve() {
		assertEquals(0, Timing.frontDelay(0, 20));
		assertEquals(20, Timing.frontDelay(1, 20));
		for (double share : new double[] {0.2, 0.5, 0.8}) {
			int delay = Timing.frontDelay(share, 100);
			assertEquals(share, Timing.frontRadius(delay / 100.0), 0.02);
		}
		// Rings spaced evenly in space arrive further apart in time: fast, then slow.
		int a = Timing.frontDelay(1 / 3.0, 30), b = Timing.frontDelay(2 / 3.0, 30), c = Timing.frontDelay(1, 30);
		assertTrue(a < b - a && b - a < c - b, a + " " + b + " " + c);
	}

	@Test
	void telegraphFillReachesTheRimOnTheLastTickBeforeTheHit() {
		int ticks = 20;
		assertEquals(2, Timing.telegraphReveal(0, ticks));
		assertEquals(ticks - 4, Timing.telegraphReveal(1, ticks));
		int last = 0;
		for (int i = 0; i <= 10; i++) {
			int t = Timing.telegraphReveal(i / 10.0, ticks);
			assertTrue(t >= last);
			last = t;
		}
		assertEquals(1, Timing.telegraphReveal(0.5, 6), "a short warning shows the whole fill at once");
	}

	@Test
	void rimBrightensInTheLastThirdAndPulsesAtTheEnd() {
		assertEquals(0, Timing.rimStage(0, 30));
		assertEquals(1, Timing.rimStage(20, 30));
		assertEquals(2, Timing.rimStage(26, 30));
		assertEquals(2, Timing.rimStage(30, 30));
		assertEquals(2, Timing.rimStage(5, 8));
	}

	@Test
	void circleRimIsAClosedChainOfShortPieces() {
		double r = 6;
		List<double[]> rim = Timing.rim(new Shape.Circle(10, -4, r), 28);
		assertTrue(rim.size() >= 8 && rim.size() <= 28, "pieces " + rim.size());
		double total = 0;
		for (int i = 0; i < rim.size(); i++) {
			double[] a = rim.get(i), b = rim.get((i + 1) % rim.size());
			assertEquals(a[2], b[0], 1e-9);
			assertEquals(a[3], b[1], 1e-9);
			assertEquals(r, Math.hypot(a[0] - 10, a[1] + 4), 1e-9);
			total += Math.hypot(a[2] - a[0], a[3] - a[1]);
		}
		assertEquals(2 * Math.PI * r, total, 2 * Math.PI * r * 0.03);
	}

	@Test
	void everyShapeHasARimWithinTheBudget() {
		List<Shape> shapes = List.of(
			new Shape.Ring(0, 0, 3, 7),
			new Shape.Line(0, 0, 20, 5, 3),
			Shape.cone(0, 0, 1, 0, 90, 8),
			Shape.cone(0, 0, 0, 1, 180, 5));
		for (Shape shape : shapes) {
			List<double[]> rim = Timing.rim(shape, 28);
			assertTrue(rim.size() >= 4 && rim.size() <= 36, shape + " pieces " + rim.size());
			for (double[] p : rim) {
				assertTrue(Math.hypot(p[2] - p[0], p[3] - p[1]) < 6, "piece too long in " + shape);
			}
		}
	}

	@Test
	void coneRimRunsApexOutAlongTheArcAndBack() {
		List<double[]> rim = Timing.rim(Shape.cone(1, 2, 1, 0, 90, 8), 28);
		assertEquals(1, rim.get(0)[0], 1e-9);
		assertEquals(2, rim.get(0)[1], 1e-9);
		double[] end = rim.get(rim.size() - 1);
		assertEquals(1, end[2], 1e-9);
		assertEquals(2, end[3], 1e-9);
		assertTrue(rim.stream().anyMatch(p -> Math.abs(Math.hypot(p[0] - 1, p[1] - 2) - 8) < 1e-6), "touches the arc");
	}

	@Test
	void meteorFallSpeedsUpAndLandsOnTime() {
		assertEquals(0, Timing.fall(0), 1e-9);
		assertEquals(1, Timing.fall(1), 1e-9);
		assertTrue(Timing.fall(0.5) < 0.5);
		assertEquals(0xFF9A40, Timing.cooled(0, 0xFF9A40, 0x2E2824));
		assertEquals(0x2E2824, Timing.cooled(1, 0xFF9A40, 0x2E2824));
	}
}
