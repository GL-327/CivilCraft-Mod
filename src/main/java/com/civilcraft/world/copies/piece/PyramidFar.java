package com.civilcraft.world.copies.piece;

import java.util.ArrayList;
import java.util.List;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * The pyramid of F11 for somebody who is too far off to be sent its blocks. A server shows its land a few hundred blocks out and the
 * pyramid is a thousand wide, so what lies beyond that is drawn with a few dozen flat leaning sheets, each a stretch of eight courses or
 * of a ramp's wall. They stand in the same direction as the real thing and nearer, where the fog does not reach. Only what has no blocks
 * is drawn, so walking up to it the sheets go and the stone comes.
 *
 * <p>All of it is sums. Places are counted from the middle of the pyramid and the height of the desert.
 */
public final class PyramidFar {
	public enum Look {
		CASING, EDGE, CORE, WALL, GOLD,
		/** The lowest courses, with sand drifted against them. */
		FOOT,
		/** Desert with two kinds of dunes, and desert that is lost in the haze to the left and to the right. */
		SAND, SAND_B, SAND_LEFT, SAND_RIGHT;

		public boolean ground() {
			return compareTo(SAND) >= 0;
		}
	}

	/**
	 * A sheet: its low left corner, the way along its foot and the way up its left side, as they are, and by how much all of it is drawn
	 * nearer to the eye. {@code high} is how much of the picture is used, from its foot, and {@code side} which side of the pyramid it is on.
	 */
	public record Sheet(Look look, int side, Vec3 corner, Vec3 along, Vec3 up, double nearer, float high) {
		/** Where a place on it is drawn for an eye. */
		public Vec3 seen(Vec3 eye, double a, double b) {
			return eye.add(corner.add(along.scale(a)).add(up.scale(b)).subtract(eye).scale(nearer));
		}
	}

	private static final int COURSES = 8;
	private static final double LEAN = Pyramid.RUN / (double) Pyramid.RISE;
	/** What a sheet's near end may be nearer than its far end before it is cut in two. The less, the fewer rocks stand behind it that are before it. */
	private static final double SPREAD = 1.35;
	/** The desert that is drawn: how wide a piece is and how far it goes on to either side, both as angles, how far off it ends and how much it leans. */
	private static final double PIECE = 0.24, ASIDE = 0.6, EDGE = 2800, LEANS = 6;
	/** Where sheets are cut, so that somebody who walks does not change them at every step. */
	private static final int CUT = 24;
	/** How far off anything is drawn at the most, and how far its shadow ever goes. */
	private static final double SHOWN = 218, LONGEST = 2800;

	private PyramidFar() {
	}

	/** How far from its middle the side of the pyramid is at a height. */
	static double half(double h) {
		return Pyramid.HALF - h * LEAN;
	}

	/** How high the stone is at a place, as if it had no steps. */
	public static double stone(double px, double pz) {
		return Math.clamp((Pyramid.HALF - Math.max(Math.abs(px), Math.abs(pz))) / LEAN, 0, Pyramid.TOP);
	}

	/** Whether the pyramid stands between an eye and a place over it. */
	public static boolean hides(Vec3 eye, Vec3 to) {
		Vec3 way = to.subtract(eye);
		int steps = (int) Math.clamp(way.horizontalDistance() / 14, 8, 90);
		for (int i = 1; i < steps; i++) {
			Vec3 at = eye.add(way.scale(i / (double) steps));
			if (at.y < stone(at.x, at.z) - 1.5) {
				return true;
			}
		}
		return false;
	}

	/** A place on a side: {@code a} from left to right for somebody who looks at it, {@code out} from the middle, {@code h} up. */
	static Vec3 at(int side, double a, double out, double h) {
		return switch (side) {
			case 0 -> new Vec3(out, h, -a);
			case 1 -> new Vec3(a, h, out);
			case 2 -> new Vec3(-out, h, a);
			default -> new Vec3(-a, h, -out);
		};
	}

	private static double along(int side, Vec3 p) {
		return switch (side) {
			case 0 -> -p.z;
			case 1 -> p.x;
			case 2 -> p.z;
			default -> -p.x;
		};
	}

	static double out(int side, Vec3 p) {
		return switch (side) {
			case 0 -> p.x;
			case 1 -> p.z;
			case 2 -> -p.x;
			default -> -p.z;
		};
	}

	/**
	 * Everything that has to be drawn for an eye that is sent {@code sees} blocks of land each way. With {@code whole} the part that was
	 * never built is there as well, up to its gold tip.
	 */
	public static List<Sheet> sheets(Vec3 eye, double sees, boolean whole) {
		List<Sheet> all = new ArrayList<>();
		for (int side = 0; side < 4; side++) {
			double front = out(side, eye) - half(Math.max(0, eye.y));
			if (front < 2) {
				continue;
			}
			for (int course = 0; course < Pyramid.COURSES; course += COURSES) {
				int to = Math.min(course + COURSES, Pyramid.COURSES);
				band(all, eye, side, course, to, course == 0 ? Look.FOOT : course < 16 ? Look.CASING : course < 24 ? Look.EDGE : Look.CORE, sees);
			}
			walls(all, eye, side, sees);
			if (whole) {
				int tip = (int) (Pyramid.HALF / LEAN / Pyramid.RISE), gold = tip - 9;
				for (int course = Pyramid.COURSES; course < gold; course += COURSES) {
					band(all, eye, side, course, Math.min(course + COURSES, gold), Look.CASING, 0);
				}
				double h = gold * Pyramid.RISE, wide = half(h);
				Vec3 corner = at(side, -wide, wide, h);
				add(all, Look.GOLD, side, eye, corner, at(side, wide, wide, h).subtract(corner), at(side, -wide, 0, tip * Pyramid.RISE).subtract(corner), 1, 218);
			}
		}
		return all;
	}

	/**
	 * The directions the pyramid lies in for an eye beside it, from its left end to its right one, as angles from east to south. Null for an
	 * eye over the stone, which has it all round.
	 */
	public static double @Nullable [] fan(Vec3 eye) {
		double half = Pyramid.HALF + Pyramid.WIDE;
		if (Math.max(Math.abs(eye.x), Math.abs(eye.z)) <= half) {
			return null;
		}
		double middle = Math.atan2(-eye.z, -eye.x), left = 0, right = 0;
		for (int i = 0; i < 4; i++) {
			double off = Math.atan2((i < 2 ? half : -half) - eye.z, (i % 2 == 0 ? half : -half) - eye.x) - middle;
			off -= Math.PI * 2 * Math.round(off / (Math.PI * 2));
			left = Math.min(left, off);
			right = Math.max(right, off);
		}
		return new double[] {middle + left, middle + right};
	}

	/**
	 * The desert from the end of somebody's land to where it is lost in the haze, behind the pyramid and a way to either side of it. From a
	 * dune the pyramid would hang in the air without. It stands up like the scenery of a stage, {@code sees} blocks off, behind every sheet
	 * of the pyramid and every real dune. Its upper edge is where ground and sky meet.
	 */
	public static List<Sheet> plain(Vec3 eye, double sees) {
		List<Sheet> all = new ArrayList<>();
		double[] fan = fan(eye);
		if (fan == null || eye.y < 1) {
			return all;
		}
		int pieces = (int) Math.ceil((fan[1] - fan[0]) / PIECE);
		double each = (fan[1] - fan[0]) / pieces, high = eye.y * (1 - sees / EDGE);
		all.add(ground(Look.SAND_LEFT, eye, fan[0] - ASIDE, fan[0], sees, high));
		for (int i = 0; i < pieces; i++) {
			all.add(ground(i % 2 == 0 ? Look.SAND : Look.SAND_B, eye, fan[0] + each * i, fan[0] + each * (i + 1), sees, high));
		}
		all.add(ground(Look.SAND_RIGHT, eye, fan[1], fan[1] + ASIDE, sees, high));
		return all;
	}

	/** A stretch of it from one direction to another. It leans back a little, for its model has to. */
	private static Sheet ground(Look look, Vec3 eye, double from, double to, double sees, double high) {
		double middle = (from + to) / 2;
		Vec3 left = new Vec3(eye.x + Math.cos(from) * sees, high, eye.z + Math.sin(from) * sees), right = new Vec3(eye.x + Math.cos(to) * sees, high, eye.z + Math.sin(to) * sees);
		Vec3 up = new Vec3(Math.cos(middle) * LEANS, high + 8, Math.sin(middle) * LEANS);
		return new Sheet(look, 0, left.subtract(up), right.subtract(left), up, 1, 1);
	}

	/**
	 * The shadow of it on the desert at an hour of the evening for an eye over the ground, or null when there is none to see. It goes out to
	 * the east and it comes to a point. The pyramid does not.
	 */
	public static @Nullable Sheet shadow(Vec3 eye, double hour, double sees) {
		if (hour < 9000 || hour > 12760 || eye.y < 24) {
			return null;
		}
		double sun = Math.toRadians(Math.max(4, (12786 - hour) / 12000 * 180)), out = Math.min(LONGEST, Pyramid.HALF / LEAN / Math.tan(sun) - Pyramid.HALF), least = 0, shown = shown(sees);
		if (eye.y > Pyramid.TOP + 4 && Math.max(Math.abs(eye.x), Math.abs(eye.z)) < Pyramid.HALF) {
			// From high over the field it has to be drawn lower than the field is, so it cannot be brought as near and has to be shorter.
			least = (eye.y - Pyramid.TOP + 1) / eye.y;
			out = Math.min(out, Math.sqrt(Math.max(0, shown * shown / (least * least) - eye.y * eye.y - eye.z * eye.z)) - Pyramid.HALF + eye.x);
		}
		Vec3 corner = new Vec3(Pyramid.HALF, 0.5, Pyramid.HALF), along = new Vec3(0, 0, -2 * Pyramid.HALF);
		double nearer = Math.min(1, shown / Math.max(eye.distanceTo(new Vec3(Pyramid.HALF + out, 0, 0)), Math.max(eye.distanceTo(corner), eye.distanceTo(corner.add(along)))));
		return out < 60 || nearer < least ? null : new Sheet(Look.GOLD, 0, corner, along, new Vec3(out, 0, 0), nearer, 1);
	}

	/** How far off the pyramid is drawn at the most, which is always before the desert behind it. */
	private static double shown(double sees) {
		return Math.max(54, Math.min(SHOWN, sees - 12));
	}

	/** Eight courses of one side, without what is near enough to be there. */
	private static void band(List<Sheet> all, Vec3 eye, int side, int from, int to, Look look, double sees) {
		double h0 = from * Pyramid.RISE, h1 = to * Pyramid.RISE, w0 = half(h0), lean = (h1 - h0) * LEAN;
		// Its upper edge is the one further off, and that is the first to go.
		double away = Math.max(Math.abs(out(side, eye) - half(h1)), Math.abs(out(side, eye) - w0)), here = along(side, eye), near = away < sees ? Math.sqrt(sees * sees - away * away) : 0;
		float high = (to - from) / (float) COURSES;
		Vec3 left = at(side, lean, w0 - lean, h1).subtract(at(side, 0, w0, h0)), right = at(side, -lean, w0 - lean, h1).subtract(at(side, 0, w0, h0));
		double cutLeft = Math.ceil((here - near) / CUT) * CUT, cutRight = Math.floor((here + near) / CUT) * CUT;
		if (near == 0 || cutRight < -w0 + 2 * lean || cutLeft > w0 - 2 * lean) {
			// Nothing of it is near, or no more than a slanted end, and no sheet can stop inside one of those.
			cutLeft = cutRight = 0;
		}
		cut(all, eye, side, look, high, -w0, cutLeft, w0, h0, left, sees);
		cut(all, eye, side, look, high, cutRight, w0, w0, h0, right, sees);
	}

	/** One stretch of a band, in as many sheets as its depth asks for. */
	private static void cut(List<Sheet> all, Vec3 eye, int side, Look look, float high, double a0, double a1, double out, double h, Vec3 up, double sees) {
		if (a1 - a0 < 4) {
			return;
		}
		double here = Math.clamp(along(side, eye), a0, a1), near = eye.distanceTo(at(side, here, out, h)), far = Math.max(eye.distanceTo(at(side, a0, out, h)), eye.distanceTo(at(side, a1, out, h)));
		double most = sees == 0 ? 120 : shown(sees);
		if (far > most && far > (sees == 0 ? 1.7 : SPREAD) * near && a1 - a0 > 2 * CUT) {
			// Right in front of somebody, or else where the one part is as much shorter than the other as it is nearer.
			double mid = here - a0 > CUT && a1 - here > CUT ? here : a0 + (a1 - a0) * (here - a0 > a1 - here ? 0.62 : 0.38);
			mid = Math.clamp(Math.round(mid / CUT) * CUT, a0 + 4, a1 - 4);
			cut(all, eye, side, look, high, a0, mid, out, h, up, sees);
			cut(all, eye, side, look, high, mid, a1, out, h, up, sees);
			return;
		}
		add(all, look, side, eye, at(side, a0, out, h), at(side, a1, out, h).subtract(at(side, a0, out, h)), up, high, most);
	}

	/**
	 * The walls of the two ramps that cross a side, in stretches. Each is before all courses that are seen behind it: it is drawn nearer by as
	 * much as they are, or all of it is nearer than any of them.
	 */
	private static void walls(List<Sheet> all, Vec3 eye, int side, double sees) {
		List<Sheet> courses = all.stream().filter(sheet -> sheet.side == side).toList();
		double[][] legs = {{Pyramid.HALF, 0, -(Pyramid.TURN - Pyramid.HALF), Pyramid.CORNER, 7}, {Pyramid.BEND, Pyramid.CORNER, Pyramid.BEND - (Pyramid.HEAD - Pyramid.TURN), Pyramid.TOP, 4}};
		for (double[] leg : legs) {
			int parts = (int) leg[4];
			for (int i = 0; i < parts; i++) {
				double t0 = i / (double) parts, t1 = (i + 1) / (double) parts, h0 = leg[1] + (leg[3] - leg[1]) * t0, h1 = leg[1] + (leg[3] - leg[1]) * t1;
				double a0 = leg[0] + (leg[2] - leg[0]) * t0, a1 = leg[0] + (leg[2] - leg[0]) * t1, deep = Math.min(Pyramid.WIDE / LEAN, (h0 + h1) / 2);
				// The one end further left is the higher one.
				Vec3 high = at(side, a1, half(h1) + Pyramid.WIDE, h1), low = at(side, a0, half(h0) + Pyramid.WIDE, h0);
				if (Math.max(flat(eye, high), flat(eye, low)) < sees) {
					continue;
				}
				double far = Math.max(eye.distanceTo(high), eye.distanceTo(low));
				Sheet wall = new Sheet(Look.WALL, side, high.add(0, -deep, 0), low.subtract(high), new Vec3(0, deep, 0), nearer(shown(sees), far), (float) Math.min(1, deep / 37));
				Vec3 middle = high.add(low).scale(0.5);
				double facing = Math.atan2(middle.z - eye.z, middle.x - eye.x), nearer = wall.nearer;
				double[] wide = span(eye, facing, wall);
				for (Sheet course : courses) {
					double[] other = span(eye, facing, course);
					if (other[0] < wide[1] && other[1] > wide[0] && other[2] < wide[3] && other[3] > wide[2]) {
						nearer = Math.min(nearer, Math.max(course.nearer, closest(eye, course) * course.nearer * 0.98 / far));
					}
				}
				all.add(new Sheet(wall.look, side, wall.corner, wall.along, wall.up, nearer, wall.high));
			}
		}
	}

	/** How far off the nearest place on the lower or the upper edge of a sheet is. */
	private static double closest(Vec3 eye, Sheet sheet) {
		double least = Double.MAX_VALUE;
		for (int i = 0; i < 2; i++) {
			Vec3 from = sheet.corner.add(sheet.up.scale(i));
			double t = Math.clamp(eye.subtract(from).dot(sheet.along) / sheet.along.lengthSqr(), 0, 1);
			least = Math.min(least, eye.distanceTo(from.add(sheet.along.scale(t))));
		}
		return least;
	}

	/** How far a sheet goes to the left and to the right of a direction for an eye, how low and how high. */
	private static double[] span(Vec3 eye, double facing, Sheet sheet) {
		double left = Math.PI, right = -Math.PI, low = Math.PI, high = -Math.PI;
		for (int i = 0; i < 4; i++) {
			Vec3 at = sheet.corner.add(sheet.along.scale(i & 1)).add(sheet.up.scale(i >> 1));
			double off = Math.atan2(at.z - eye.z, at.x - eye.x) - facing;
			off -= Math.PI * 2 * Math.round(off / (Math.PI * 2));
			left = Math.min(left, off);
			right = Math.max(right, off);
			double rise = Math.atan2(at.y - eye.y, flat(eye, at));
			low = Math.min(low, rise);
			high = Math.max(high, rise);
		}
		return new double[] {left, right, low, high};
	}

	private static double flat(Vec3 a, Vec3 b) {
		return Math.hypot(a.x - b.x, a.z - b.z);
	}

	private static void add(List<Sheet> all, Look look, int side, Vec3 eye, Vec3 corner, Vec3 along, Vec3 up, float high, double most) {
		double far = 0;
		for (int i = 0; i < 4; i++) {
			far = Math.max(far, eye.distanceTo(corner.add(along.scale(i & 1)).add(up.scale(i >> 1))));
		}
		all.add(new Sheet(look, side, corner, along, up, nearer(most, far), high));
	}

	/** By how much something is drawn nearer whose far end is {@code far} off. In steps, so that somebody who walks only shifts a sheet and does not stretch it. */
	private static double nearer(double most, double far) {
		return Math.max(0.0125, Math.floor(Math.min(1, most / far) * 80) / 80);
	}
}
