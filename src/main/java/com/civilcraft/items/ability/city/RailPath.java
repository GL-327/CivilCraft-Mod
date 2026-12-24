package com.civilcraft.items.ability.city;

import java.util.ArrayList;
import java.util.List;

/**
 * The beam a handcar lays ahead of itself, one length for every tick. It turns towards where the rider looks, climbs and falls gently,
 * rises in time for what is in its way and ends at a wall. Yaws and pitches are the game's: 0 looks to +Z, looking up is below 0.
 * Nothing else here knows the game.
 */
final class RailPath {
	/** Blocks for each length, which is eighteen a second. */
	static final double LENGTH = 0.9;
	/** How many lengths lie ahead of the car. */
	static final int AHEAD = 5;
	private static final double TURN = 6;
	private static final double TILT = 2.5;
	private static final double UP = 14;
	private static final double DOWN = 22;
	/** Looking a little up or down is only looking. */
	private static final double LEVEL_UP = 8;
	private static final double LEVEL_DOWN = 14;
	/** What it can get over, how far ahead it looks for that and how fast it rises for it. */
	private static final double OVER = 2;
	private static final double AT_ONCE = 1.25;
	private static final int LOOK = 4;
	private static final double PART = 0.25;

	/** A place on the beam, with the way the beam goes there. */
	record Node(double x, double y, double z, double yaw) {
	}

	/** Whether somebody in the car fits at a place, which is under the middle of their feet. */
	@FunctionalInterface
	interface Room {
		boolean free(double x, double y, double z);
	}

	private final List<Node> nodes = new ArrayList<>();
	private double yaw;
	private double slope;

	RailPath(double x, double y, double z, double yaw) {
		this.yaw = yaw;
		nodes.add(new Node(x, y, z, yaw));
	}

	/** Lays one more length towards where somebody looks. False at a wall, and then nothing is laid. */
	boolean lay(double lookYaw, double lookPitch, Room room) {
		Node last = nodes.getLast();
		double turned = yaw + Math.clamp(wrap(lookYaw - yaw), -TURN, TURN);
		double tilted = slope + Math.clamp(slope(lookPitch) - slope, -TILT, TILT);
		double dx = -Math.sin(Math.toRadians(turned)) * LENGTH, dz = Math.cos(Math.toRadians(turned)) * LENGTH;
		double rise = Math.tan(Math.toRadians(tilted)) * LENGTH;
		double first = lift(last.x() + dx, last.y() + rise, last.z() + dz, room);
		if (Double.isNaN(first) || first > AT_ONCE) {
			return false;
		}
		// Something further on is climbed from here, so that the beam does not go up like a stair.
		double climb = first;
		for (int k = 2; k <= LOOK; k++) {
			double lift = lift(last.x() + dx * k, last.y() + rise * k, last.z() + dz * k, room);
			if (Double.isNaN(lift)) {
				break;
			}
			climb = Math.max(climb, lift / k);
		}
		if (climb > first && !room.free(last.x() + dx, last.y() + rise + climb, last.z() + dz)) {
			climb = first;
		}
		yaw = turned;
		slope = climb > 0 ? Math.max(0, tilted) : tilted;
		nodes.add(new Node(last.x() + dx, last.y() + rise + climb, last.z() + dz, turned));
		return true;
	}

	/** The least that a place has to be higher to be free. NaN when that is too much. */
	private static double lift(double x, double y, double z, Room room) {
		for (double up = 0; up <= OVER; up += PART) {
			if (room.free(x, y + up, z)) {
				return up;
			}
		}
		return Double.NaN;
	}

	/** The slope that goes with looking up or down, in degrees. */
	static double slope(double pitch) {
		if (pitch < -LEVEL_UP) {
			return Math.min(UP, (-pitch - LEVEL_UP) * 0.7);
		}
		return pitch > LEVEL_DOWN ? -Math.min(DOWN, (pitch - LEVEL_DOWN) * 0.7) : 0;
	}

	/** The number of the last node. */
	int end() {
		return nodes.size() - 1;
	}

	Node node(int index) {
		return nodes.get(Math.clamp(index, 0, end()));
	}

	/** A place between two nodes. Over the end the beam is taken to go straight on. */
	Node at(double s) {
		if (end() == 0) {
			Node only = nodes.getFirst();
			double yaw = Math.toRadians(only.yaw());
			return new Node(only.x() - Math.sin(yaw) * LENGTH * s, only.y(), only.z() + Math.cos(yaw) * LENGTH * s, only.yaw());
		}
		int i = Math.clamp((int) Math.floor(s), 0, end() - 1);
		Node a = nodes.get(i), b = nodes.get(i + 1);
		double k = s - i;
		return new Node(a.x() + (b.x() - a.x()) * k, a.y() + (b.y() - a.y()) * k, a.z() + (b.z() - a.z()) * k, a.yaw() + wrap(b.yaw() - a.yaw()) * Math.clamp(k, 0, 1));
	}

	/** How far the car goes in a tick with so many lengths left: at full speed, and braking over the last three. */
	static double speed(double left) {
		return Math.min(left, Math.clamp(left / 3, 0.2, 1));
	}

	static double wrap(double degrees) {
		double d = degrees % 360;
		return d >= 180 ? d - 360 : d < -180 ? d + 360 : d;
	}
}
