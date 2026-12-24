package com.civilcraft.world.copies.piece;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.List;
import java.util.Random;
import net.minecraft.world.phys.Vec3;
import org.junit.jupiter.api.Test;

class PyramidFarTest {
	private static final double SEES = 230;

	/** What is drawn for somebody far off stays inside the fog, lies in the direction of the real thing and costs a few dozen displays. */
	@Test
	void theSheetsAreFewAndNearEnough() {
		for (Vec3 eye : List.of(new Vec3(0, 2, 640), new Vec3(300, 2, 884), new Vec3(700, 2, 700), new Vec3(-900, 20, 100), new Vec3(0, 233, 200), new Vec3(389, 149, 389), new Vec3(0, 2, 2200))) {
			List<PyramidFar.Sheet> sheets = PyramidFar.sheets(eye, SEES, true);
			assertTrue(sheets.size() <= 150, "from " + eye + " there are " + sheets.size() + " while it is finished");
			int half = PyramidFar.sheets(eye, SEES, false).size();
			assertTrue(half <= 100, "from " + eye + " there are " + half);
			for (PyramidFar.Sheet sheet : sheets) {
				for (double a : new double[] {0, 1}) {
					for (double b : new double[] {0, 1}) {
						Vec3 real = sheet.corner().add(sheet.along().scale(a)).add(sheet.up().scale(b)), drawn = sheet.seen(eye, a, b);
						assertEquals(1, real.subtract(eye).normalize().dot(drawn.subtract(eye).normalize()), 1.0E-6, "the same way");
						assertTrue(sheet.nearer() > 0 && sheet.nearer() <= 1, "never further off than it is");
						assertTrue(sheet.look() == PyramidFar.Look.GOLD || drawn.distanceTo(eye) > Math.min(sheet.look() == PyramidFar.Look.WALL ? 95 : 130, real.distanceTo(eye) * 0.98) || whole(sheet) || PyramidFar.fan(eye) == null, "from " + eye + " " + sheet + " is only " + drawn.distanceTo(eye) + " off, before every rock on the way");
					}
				}
			}
		}
	}

	/** The part that was never built is only there for a second. */
	private static boolean whole(PyramidFar.Sheet sheet) {
		return sheet.corner().y >= Pyramid.TOP - 1;
	}

	/** Walls of the ramps are before the courses behind them, or half of a ramp would be inside the stone. */
	@Test
	void theRampsAreBeforeTheStone() {
		for (Vec3 eye : List.of(new Vec3(60, 30, 720), new Vec3(-980, 58, -560), new Vec3(0, 2, 640), new Vec3(700, 2, 700), new Vec3(-640, 26, 200), new Vec3(1800, 40, 300))) {
			List<PyramidFar.Sheet> sheets = PyramidFar.sheets(eye, SEES, false);
			for (PyramidFar.Sheet wall : sheets.stream().filter(sheet -> sheet.look() == PyramidFar.Look.WALL).toList()) {
				for (double a = 0.05; a < 1; a += 0.15) {
					for (double b : new double[] {0.35, 0.65, 0.95}) {
						Vec3 at = wall.seen(eye, a, b), ray = at.subtract(eye);
						for (PyramidFar.Sheet course : sheets) {
							if (course.look() != PyramidFar.Look.WALL && course.side() == wall.side() && hit(course, eye, ray)) {
								Vec3 n = course.along().cross(course.up());
								double t = course.seen(eye, 0, 0).subtract(eye).dot(n) / ray.dot(n);
								assertTrue(t > 0.999, "from " + eye + " a wall " + ray.length() + " off is behind a course " + ray.length() * t + " off");
							}
						}
					}
				}
			}
		}
	}

	@Test
	void fromTheStreetNothingIsSeenOfTheOtherSide() {
		assertTrue(PyramidFar.sheets(new Vec3(0, 2, 640), SEES, false).stream().allMatch(sheet -> sheet.side() == 1), "only the south side");
		assertTrue(PyramidFar.hides(new Vec3(0, 2, 640), new Vec3(0, 100, -400)));
		assertTrue(PyramidFar.hides(new Vec3(0, 2, 640), new Vec3(0, 240, 0)), "at its lowest the bob is behind the edge");
		assertTrue(!PyramidFar.hides(new Vec3(0, 2, 640), new Vec3(150, 330, 190)), "and at the end of its swing it looks over it");
		assertTrue(!PyramidFar.hides(new Vec3(0, 2, 640), new Vec3(0, 600, 0)), "the line is always there");
		assertTrue(PyramidFar.hides(new Vec3(0, 2, 400), new Vec3(0, 400, 0)), "and nothing at all from inside");
	}

	/** Whatever is too far off to have blocks has a sheet over it, from wherever it is looked at. A hole would show the sky through the stone. */
	@Test
	void thereAreNoHolesInIt() {
		Random random = new Random(11);
		for (int i = 0; i < 600; i++) {
			double turn = random.nextDouble() * Math.PI * 2, far = 1 + random.nextDouble() * (i % 3 == 0 ? 1.5 : 0.35), wide = Math.max(Math.abs(Math.cos(turn)), Math.abs(Math.sin(turn)));
			Vec3 eye = new Vec3(Math.cos(turn) / wide * far * 545, i % 4 == 0 ? 60 : 3, Math.sin(turn) / wide * far * 545);
			List<PyramidFar.Sheet> sheets = PyramidFar.sheets(eye, SEES, false);
			for (int side = 0; side < 4; side++) {
				if (PyramidFar.out(side, eye) < PyramidFar.half(0) + 2) {
					continue;
				}
				for (int n = 0; n < 160; n++) {
					double h = 0.5 + random.nextDouble() * (Pyramid.TOP - 1), out = PyramidFar.half(h), a = (random.nextDouble() * 2 - 1) * (out - 0.5);
					Vec3 at = PyramidFar.at(side, a, out, h);
					if (Math.hypot(at.x - eye.x, at.z - eye.z) < SEES + 1) {
						continue;
					}
					int on = side;
					assertTrue(sheets.stream().anyMatch(sheet -> sheet.side() == on && sheet.look() != PyramidFar.Look.WALL && covers(sheet, at)), "nothing over " + at + " on side " + side + " from " + eye);
				}
			}
		}
	}

	/** The desert is behind every sheet of the pyramid and before no land that has come over, and it shows no sky below where the two meet. */
	@Test
	void theDesertGoesOnBehindIt() {
		for (Vec3 eye : List.of(new Vec3(-980, 58, -560), new Vec3(0, 2, 640), new Vec3(-1500, 90, -900), new Vec3(700, 210, 720), new Vec3(-600, 40, -600), new Vec3(2200, 20, 0))) {
			for (double sees : new double[] {70, 134, SEES, 480}) {
				List<PyramidFar.Sheet> plain = PyramidFar.plain(eye, sees);
				double last = 0;
				for (PyramidFar.Sheet sheet : PyramidFar.sheets(eye, sees, false)) {
					for (int i = 0; i < 4; i++) {
						last = Math.max(last, sheet.seen(eye, i & 1, i >> 1).distanceTo(eye));
					}
				}
				double[] fan = PyramidFar.fan(eye);
				for (PyramidFar.Sheet sheet : plain) {
					boolean side = sheet.look() == PyramidFar.Look.SAND_LEFT || sheet.look() == PyramidFar.Look.SAND_RIGHT;
					for (double a = 0; a <= 1; a += 0.25) {
						for (double b = 0; b <= 1; b += 0.25) {
							Vec3 at = sheet.seen(eye, a, b);
							double off = Math.hypot(at.x - eye.x, at.z - eye.z);
							assertTrue(off > sees * (side ? 0.95 : 0.99) - 6.5 && off < sees + 0.01, "from " + eye + " with " + sees + " it is " + off + " off");
							assertTrue(side || off > last, "from " + eye + " with " + sees + " it is " + off + " off and the pyramid " + last);
						}
					}
				}
				for (double way = fan[0]; way <= fan[1]; way += 0.01) {
					for (double down = eye.y / 2700; down < Math.min(0.6, eye.y / sees); down += 0.01) {
						Vec3 ray = new Vec3(Math.cos(way), -down, Math.sin(way));
						assertTrue(plain.stream().anyMatch(sheet -> hit(sheet, eye, ray)), "from " + eye + " with " + sees + " there is sky towards " + ray);
					}
				}
			}
		}
		assertTrue(PyramidFar.plain(new Vec3(100, 240, 0), SEES).isEmpty(), "nobody on the field needs it");
	}

	private static boolean hit(PyramidFar.Sheet sheet, Vec3 eye, Vec3 ray) {
		Vec3 n = sheet.along().cross(sheet.up()), to = sheet.corner().subtract(eye);
		double t = to.dot(n) / ray.dot(n);
		Vec3 on = ray.scale(t).subtract(to);
		double aa = sheet.along().lengthSqr(), bb = sheet.up().lengthSqr(), ab = sheet.along().dot(sheet.up()), pa = on.dot(sheet.along()), pb = on.dot(sheet.up()), d = aa * bb - ab * ab;
		double a = (pa * bb - pb * ab) / d, b = (pb * aa - pa * ab) / d;
		return t > 0 && a > -1.0E-6 && a < 1 + 1.0E-6 && b > -1.0E-6 && b < 1 + 1.0E-6;
	}

	/** In the evening the shadow runs out to the east. Whoever stands on the field or on a stack sees it past the edge and never on the stone. */
	@Test
	void theShadowNeverLiesOnTheField() {
		assertNull(PyramidFar.shadow(new Vec3(300, 232.6, 0), 6000, SEES), "not at noon");
		assertNull(PyramidFar.shadow(new Vec3(700, 2, 0), 12300, SEES), "nor for somebody who stands in it");
		double last = 0;
		for (int hour = 11200; hour <= 12700; hour += 300) {
			PyramidFar.Sheet sheet = PyramidFar.shadow(new Vec3(300, 232.6, 0), hour, SEES);
			assertNotNull(sheet, "at " + hour);
			assertTrue(sheet.up().x >= last, "it grows");
			last = sheet.up().x;
		}
		assertTrue(last > 2000, "and at the end it is " + last + " long");
		int seen = 0;
		for (double y = 232; y < 340; y += 4) {
			for (double x = -300; x <= 480; x += 60) {
				PyramidFar.Sheet sheet = PyramidFar.shadow(new Vec3(x, y, 100), 12400, SEES);
				if (sheet != null) {
					seen++;
					assertTrue(sheet.seen(new Vec3(x, y, 100), 0.5, 0.5).y < Pyramid.TOP, "from " + x + " " + y + " it is drawn at " + sheet.seen(new Vec3(x, y, 100), 0.5, 0.5).y);
				}
			}
		}
		assertNotNull(PyramidFar.shadow(new Vec3(307, Pyramid.TOP + 47.6, 180), 12400, SEES), "from the top of a stack it is there");
		assertTrue(seen > 100, "and from most other places, " + seen);
	}

	/** Whether a place on the stone lies on a sheet. */
	private static boolean covers(PyramidFar.Sheet sheet, Vec3 at) {
		Vec3 to = at.subtract(sheet.corner()), a = sheet.along(), b = sheet.up();
		double aa = a.dot(a), bb = b.dot(b), ab = a.dot(b), ta = to.dot(a), tb = to.dot(b), all = aa * bb - ab * ab, u = (ta * bb - tb * ab) / all, v = (tb * aa - ta * ab) / all;
		return u > -0.002 && u < 1.002 && v > -0.002 && v < 1.002;
	}
}
