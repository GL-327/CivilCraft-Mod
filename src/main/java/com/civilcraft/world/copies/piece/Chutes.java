package com.civilcraft.world.copies.piece;

import java.util.ArrayList;
import java.util.List;
import net.minecraft.world.phys.Vec3;

/**
 * The ways the snow comes down the great wall of E12: every place where one of the six gullies crosses the road, with the line it takes from the
 * edge of the ramp above or from the ridge, over the road and on down to whatever is below. Counted from the middle of the wall.
 */
public final class Chutes {
	/** Half the width of what comes down. */
	public static final double WIDE = 8.5;

	/** One of them: which ramp it crosses, where along the road, the line down and how far along it the road begins and ends. */
	public record Chute(int ramp, int gully, double s, Vec3 road, List<Vec3> line, double enters, double leaves, double length) {
		/** A place on the line, so many blocks down it. */
		public Vec3 at(double far) {
			double left = Math.max(0, far);
			for (int i = 1; i < line.size(); i++) {
				double part = line.get(i).distanceTo(line.get(i - 1));
				if (left <= part) {
					return line.get(i - 1).lerp(line.get(i), part < 1.0E-6 ? 0 : left / part);
				}
				left -= part;
			}
			return line.getLast();
		}

		/** Whether somebody stands on the road where it comes over. */
		public boolean meets(double px, double y, double pz) {
			return Math.abs(px - road.x) < WIDE && Math.abs(pz - road.z) < CrossingRoad.HALF + 1.5 && y > road.y - 2.5 && y < road.y + 7;
		}
	}

	private static volatile List<Chute> all;

	private Chutes() {
	}

	public static List<Chute> all() {
		List<Chute> made = all;
		if (made == null) {
			made = new ArrayList<>();
			for (int ramp = 0; ramp < 6; ramp++) {
				double a = CrossingRoad.at(CrossingRoad.rampFrom(ramp)).x, b = CrossingRoad.at(CrossingRoad.rampTo(ramp)).x;
				for (int n = -3; n <= 2; n++) {
					double x = CrossingRoad.gully(n, ramp);
					if (x > Math.min(a, b) + 14 && x < Math.max(a, b) - 14) {
						made.add(chute(ramp, n, x));
					}
				}
			}
			all = made = List.copyOf(made);
		}
		return made;
	}

	private static Chute chute(int ramp, int n, double x) {
		double s = CrossingRoad.across(ramp, x);
		Vec3 road = CrossingRoad.at(s);
		int column = (int) Math.floor(x);
		double[] over = ramp < 5 ? CrossingWall.rim(ramp + 1, column) : null;
		double top = Math.min(road.y + 80, over != null ? over[0] - 3 : CrossingWall.slice(column).ridge - 3), inner = CrossingWall.inner(ramp, x), outer = road.z * 2 - inner;
		List<Vec3> line = new ArrayList<>();
		for (double y = top; y > road.y + 3; y -= 3) {
			line.add(on(x + (y - road.y) * 7 / 62, y, inner));
		}
		double enters = length(line) + (line.isEmpty() ? 0 : line.getLast().distanceTo(new Vec3(x, road.y + 0.6, inner)));
		line.add(new Vec3(x, road.y + 0.6, inner));
		line.add(new Vec3(x, road.y + 0.6, outer));
		double leaves = length(line);
		// Below it there is the next ramp, or the snow of the valley.
		double[] under = ramp > 0 ? CrossingWall.rim(ramp - 1, column) : null;
		double floor = under != null ? under[0] : CrossingRoad.FOOT, end = under != null ? CrossingRoad.at(CrossingRoad.across(ramp - 1, x)).z : CrossingWall.slice(column).foot + 9;
		for (double y = road.y - 3; y > floor + 2; y -= 3) {
			line.add(on(x + (y - road.y) * 7 / 62, y, outer));
		}
		line.add(new Vec3(x + (floor - road.y) * 7 / 62, floor + 0.6, end));
		return new Chute(ramp, n, s, road, List.copyOf(line), enters, leaves, length(line));
	}

	/** Just off the rock at a height. */
	private static Vec3 on(double x, double y, double most) {
		return new Vec3(x, y, CrossingWall.slice((int) Math.floor(x)).at((int) Math.floor(y)) + 2.2);
	}

	private static double length(List<Vec3> line) {
		double all = 0;
		for (int i = 1; i < line.size(); i++) {
			all += line.get(i).distanceTo(line.get(i - 1));
		}
		return all;
	}
}
