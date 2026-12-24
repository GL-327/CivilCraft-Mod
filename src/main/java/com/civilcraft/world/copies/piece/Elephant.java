package com.civilcraft.world.copies.piece;

import net.minecraft.world.phys.Vec3;
import org.joml.Quaternionf;

/**
 * One elephant of E12 as sums: a jointed board forty blocks high at the shoulder with a castle on his back. Where each of his parts is pinned to
 * the next and how it hangs at a moment of his walk. {@code tools/crossing_elephant.py} paints the parts and has the same numbers.
 *
 * <p>A place on him is counted from the ground under his middle: {@code a} forward, {@code h} up and {@code b} to his right, in blocks. An angle is
 * counted from hanging straight down and is more than nought when the lower end is in front.
 */
public final class Elephant {
	/** What he is made of. Every part is an item model of its own in models/item/crossing. */
	public enum Part {
		TORSO("torso"), HEAD("head"), EAR("ear"), TRUNK_0("trunk0"), TRUNK_1("trunk1"), TRUNK_2("trunk2"), TRUNK_3("trunk3"), TAIL("tail"), CASTLE("castle"),
		THIGH_HR("thigh_hind"), SHIN_HR("shin_hind"), FOOT_HR("foot_hind"), THIGH_FR("thigh_fore"), SHIN_FR("shin_fore"), FOOT_FR("foot_fore"),
		THIGH_HL("thigh_hind"), SHIN_HL("shin_hind"), FOOT_HL("foot_hind"), THIGH_FL("thigh_fore"), SHIN_FL("shin_fore"), FOOT_FL("foot_fore");

		public final String model;

		Part(String model) {
			this.model = model;
		}

		/** Whether it is painted in the colour its elephant wears. */
		public boolean dyed() {
			return this == TORSO || this == CASTLE;
		}
	}

	/** Where a part is and how it hangs. */
	public record Pin(double a, double h, double b, double turn) {
	}

	public static final Part[] PARTS = Part.values();
	/** The size a part is shown at: sixteen units of a model are a block at 1 and a unit is a block here. */
	public static final float SIZE = 16;
	/** How far he gets with one step of every leg. */
	public static final double STRIDE = 16.25;
	/** How high he is at the shoulder, with his castle and with its flags. */
	public static final double SHOULDER = 40, HIGH = 70, FLAGS = 78;
	/** Half his length without his trunk, and half his thickness: of his body, of his legs and of the castle. */
	public static final double HALF = 18, THIN = 1.2, LEGS = 2.4, WALLS = 2.5;

	private static final double THIGH = 10.0, SHIN = 7.4, ANKLE = 2.8, ASIDE = 1.9;
	private static final double[] HIP = {-10.6, 20.0}, FORE = {8.4, 20.0}, LINKS = {6.9, 6.4, 5.7, 5.4};
	private static final double STAND = 0.64, REACH = 5.2, LIFT = 2.6, SOLE = 2.7;

	private Elephant() {
	}

	/**
	 * How all of him hangs after so many steps. {@code steps} is how far he has walked in strides, {@code time} is in seconds and only moves what
	 * hangs loose. Which part is which is in {@link #PARTS}.
	 */
	public static Pin[] pose(double steps, double time) {
		Pin[] all = new Pin[PARTS.length];
		double turn = steps * Math.PI * 2, bob = 0.16 * Math.sin(turn * 2), nod = 0.022 * Math.sin(turn * 2 + 0.6), sway = Math.sin(turn);
		all[0] = new Pin(0, 26 + bob, 0, 0);
		all[1] = new Pin(13.5, 33.0 + bob, 0, nod);
		all[2] = new Pin(13.0, 37.4 + bob, 0, 0.055 * Math.sin(turn + 1.0) + 0.03 * Math.sin(time * 0.9));
		double a = 13.5 + 8.1 * Math.cos(nod) + 3.4 * Math.sin(nod), h = 33.0 + bob - 3.4 * Math.cos(nod) + 8.1 * Math.sin(nod), hang = 0.24 + 0.06 * Math.sin(turn * 2) + 0.05 * Math.sin(time * 0.37);
		double[] bend = {-0.22, -0.16, 0.62, 0};
		for (int i = 0; i < 4; i++) {
			all[3 + i] = new Pin(a, h, 0, hang);
			a += Math.sin(hang) * LINKS[i];
			h -= Math.cos(hang) * LINKS[i];
			hang += bend[i] + 0.06 * Math.sin(turn * 2 - i * 0.9);
		}
		all[7] = new Pin(-17.4, 34.2 + bob, 0, 0.13 * sway);
		all[8] = new Pin(0, 56 + bob, 0, 0);
		// Hind right, fore right, hind left, fore left: each a quarter of a stride after the one before, as heavy animals go.
		for (int leg = 0; leg < 4; leg++) {
			boolean hind = leg % 2 == 0, right = leg < 2;
			double[] hip = hind ? HIP : FORE;
			double[] angles = leg(steps + (hind ? 0 : 0.25) + (right ? 0 : 0.5), hind, bob);
			double kneeA = hip[0] + Math.sin(angles[0]) * THIGH, kneeH = hip[1] + bob - Math.cos(angles[0]) * THIGH, side = right ? ASIDE : -ASIDE;
			all[9 + leg * 3] = new Pin(hip[0], hip[1] + bob, side, angles[0]);
			all[10 + leg * 3] = new Pin(kneeA, kneeH, side, angles[1]);
			all[11 + leg * 3] = new Pin(kneeA + Math.sin(angles[1]) * SHIN, kneeH - Math.cos(angles[1]) * SHIN, side, angles[2]);
		}
		return all;
	}

	/** Thigh, shin and foot of one leg. A foot that stands stays where it was put down while the rest of him goes on over it. */
	private static double[] leg(double phase, boolean hind, double bob) {
		phase -= Math.floor(phase);
		double x, y = 0, tip = 0;
		if (phase < STAND) {
			x = REACH * (1 - 2 * phase / STAND);
		} else {
			double t = (phase - STAND) / (1 - STAND), e = t * t * (3 - 2 * t);
			x = REACH * (2 * e - 1);
			y = LIFT * Math.sin(Math.PI * t);
			tip = -0.5 * Math.sin(Math.PI * Math.min(1, t * 1.3));
		}
		double down = 20.0 + bob - ANKLE - y, most = THIGH + SHIN - 0.02;
		if (Math.hypot(x, down) > most) {
			// Too far for a flat foot: it comes down on its heel and leaves over its toes.
			double less = Math.sqrt(most * most - x * x);
			tip += Math.signum(x) * Math.asin(Math.min(0.6, (down - less) / SOLE));
			down = less;
		}
		double d = Math.min(most, Math.hypot(x, down));
		// The three sides of the leg say how far out the knee is.
		double top = Math.acos((THIGH * THIGH + d * d - SHIN * SHIN) / (2 * THIGH * d)), knee = Math.acos((THIGH * THIGH + SHIN * SHIN - d * d) / (2 * THIGH * SHIN)), side = hind ? -1 : 1;
		double thigh = Math.atan2(x, down) + side * top;
		return new double[] {thigh, thigh - side * (Math.PI - knee), tip};
	}

	/** Where the four feet stand at a moment, forward of his middle, and whether each is down. */
	public static double[][] feet(double steps) {
		double[][] all = new double[4][];
		for (int leg = 0; leg < 4; leg++) {
			boolean hind = leg % 2 == 0, right = leg < 2;
			double phase = steps + (hind ? 0 : 0.25) + (right ? 0 : 0.5);
			phase -= Math.floor(phase);
			double t = (phase - STAND) / (1 - STAND);
			all[leg] = new double[] {(hind ? HIP[0] : FORE[0]) + (phase < STAND ? REACH * (1 - 2 * phase / STAND) : REACH * (2 * t * t * (3 - 2 * t) - 1)), right ? ASIDE : -ASIDE, phase < STAND ? phase / STAND : -1};
		}
		return all;
	}

	/** The way he stands: {@code heading} as {@link CrossingRoad#heading} counts it, {@code slope} up for more than nought. */
	public static Quaternionf stands(double heading, double slope) {
		return new Quaternionf().rotationY((float) -heading).rotateZ((float) slope);
	}

	/** Where a place on him is in the world, from the ground under his middle. */
	public static Vec3 place(double heading, double slope, double a, double h, double b) {
		double along = a * Math.cos(slope) - h * Math.sin(slope), up = a * Math.sin(slope) + h * Math.cos(slope);
		return new Vec3(along * Math.cos(heading) - b * Math.sin(heading), up, along * Math.sin(heading) + b * Math.cos(heading));
	}

	/** The other way round: which place on him a spot in the world is, as forward, up and to the right. */
	public static Vec3 on(double heading, double slope, Vec3 from) {
		double along = from.x * Math.cos(heading) + from.z * Math.sin(heading), b = from.z * Math.cos(heading) - from.x * Math.sin(heading);
		return new Vec3(along * Math.cos(slope) + from.y * Math.sin(slope), from.y * Math.cos(slope) - along * Math.sin(slope), b);
	}
}
