package com.civilcraft.bedrock;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

/** The text compass for a Bedrock player: the nearest few things the minimap would have pinned, as a distance and a direction. */
public final class Pointers {
	/** One place worth pointing at. {@code colour} is a colour code such as {@code &b}. */
	public record Spot(String colour, String label, double x, double z) {
	}

	/** A spot as it reads from where the player stands. */
	public record Reading(Spot spot, long blocks, String direction) {
		public String text() {
			return spot.colour() + spot.label() + " &f" + blocks + "m &7" + direction;
		}
	}

	private static final String[] POINTS = {"N", "NE", "E", "SE", "S", "SW", "W", "NW"};

	private Pointers() {
	}

	/** North is up the map, which is toward negative z, and east is toward positive x. */
	public static String direction(double dx, double dz) {
		double degrees = Math.toDegrees(Math.atan2(dx, -dz));
		int index = (int) Math.round(((degrees % 360) + 360) % 360 / 45) % 8;
		return POINTS[index];
	}

	/** The nearest {@code limit} spots within {@code range} blocks, nearest first. */
	public static List<Reading> nearest(List<Spot> spots, double fromX, double fromZ, int limit, double range) {
		record Measured(Spot spot, double distance, double dx, double dz) {
		}
		List<Measured> measured = new ArrayList<>();
		for (Spot spot : spots) {
			double dx = spot.x() - fromX;
			double dz = spot.z() - fromZ;
			double distance = Math.hypot(dx, dz);
			if (distance <= range) {
				measured.add(new Measured(spot, distance, dx, dz));
			}
		}
		measured.sort(Comparator.comparingDouble(Measured::distance));
		List<Reading> out = new ArrayList<>();
		for (Measured each : measured) {
			if (out.size() >= limit) {
				break;
			}
			out.add(new Reading(each.spot(), Math.round(each.distance()), direction(each.dx(), each.dz())));
		}
		return out;
	}
}
