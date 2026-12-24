package com.civilcraft.world.capitol;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.function.Function;
import org.jspecify.annotations.Nullable;

/**
 * The designed Capitol as data: which specs make it up, where each one goes and where the stations and the seasonal pieces
 * stand. It is all read from the {@code site} object of the specs {@code capitol_*.json}, so the layout and the drawing never
 * disagree. Every position here is in the site frame: x east and z south of the spawn, y up from the ground course.
 * Nothing in this class needs a running game.
 */
final class CapitolSite {
	/**
	 * The pieces in the order they are laid. A later piece sits over an earlier one where they overlap: first the ground in nine
	 * tiles, then the hall and the rail that runs through it, then the quarters round it.
	 */
	static final List<String> PIECES = List.of("capitol_ground_north_west", "capitol_ground_north_middle", "capitol_ground_north_east",
		"capitol_ground_centre_west", "capitol_ground_centre_middle", "capitol_ground_centre_east", "capitol_ground_south_west",
		"capitol_ground_south_middle", "capitol_ground_south_east", "capitol_concourse", "capitol_rail_east", "capitol_rail_west",
		"capitol_faction_hall", "capitol_library", "capitol_observatory", "capitol_practice_yard", "capitol_hunt_lodge",
		"capitol_containment_lab", "capitol_auction_room", "capitol_exchange", "capitol_bank", "capitol_post_office", "capitol_fountain",
		"capitol_workshop", "capitol_machine_hall", "capitol_enchanters_hall", "capitol_depot", "capitol_relay", "capitol_doorway_hall",
		"capitol_academy", "capitol_fish_hall", "capitol_inn", "capitol_quay", "capitol_town_houses", "capitol_south_gate");
	/** Counts up whenever the places of the site move. 1 was the octagon with its wards and 2 is the city with the monorail. */
	static final int PLAN = 2;
	/** The piece that holds the spawn and the extent of the levelled ground. */
	static final String FORECOURT = "capitol_concourse";
	/** The protected radius the site needs: every block of every piece lies inside it. */
	static final int RADIUS = 146;
	/** The piece that holds the broken doorway, and the only copy it may ever be dialled to. */
	static final String DOORWAY_HALL = "capitol_doorway_hall";
	static final String DOORWAY_COPY = "1.5";
	/** Stations an older Capitol had that the designed one no longer has. A rebuild takes them away. */
	static final Set<String> RETIRED = Set.of("tunnel_gate");

	/** A copy of a piece: the corner of its footprint after the turns and the quarter turns clockwise. */
	record Placement(int dx, int dz, int turns) {
	}

	/** {@code sink} is how many courses of the spec lie below the ground course, for a lake or a cellar. */
	record Piece(String id, boolean skin, int sizeX, int sizeY, int sizeZ, int sink, List<Placement> places) {
		int width(int turns) {
			return (turns & 1) == 0 ? sizeX : sizeZ;
		}

		int depth(int turns) {
			return (turns & 1) == 0 ? sizeZ : sizeX;
		}
	}

	/** A station and where it stands. The y is the cell the station occupies. */
	record Spot(String station, int x, int y, int z, String facing) {
	}

	/** A position in the site frame. */
	record Pos(int x, int y, int z) {
	}

	/** What a sign of the site says. The sign itself is drawn in the spec. */
	record Sign(Pos at, List<String> lines) {
	}

	/** A rectangle of carpet laid along y: both corners included. */
	record Runner(int x1, int y, int z1, int x2, int z2) {
	}

	/**
	 * The whole site. The ground is levelled inside the {@code level} box and, when {@code round} is over 0, inside that radius
	 * of the spawn too; the skirt blends it into the land beyond.
	 */
	record Layout(List<Piece> pieces, List<Spot> stations, Pos spawn, int[] level, int round, int skirt, List<Pos> planters,
		List<Pos> accents, List<Pos> lights, List<Runner> runners, Map<String, Spot> markers, List<List<Pos>> streets, List<Sign> signs, int[] lamps) {
		@Nullable Spot spotFor(String station) {
			for (Spot spot : stations) {
				if (spot.station().equals(station)) {
					return spot;
				}
			}
			return null;
		}

		/** The smallest building with this spot inside its footprint, a step in from the edge, by its id without the prefix. */
		@Nullable String buildingAt(int x, int y, int z) {
			String best = null;
			int least = Integer.MAX_VALUE;
			for (Piece piece : pieces) {
				if (piece.id().startsWith("capitol_ground") || piece.id().startsWith("capitol_rail") || y < 0 || y >= piece.sizeY() - piece.sink()) {
					continue;
				}
				for (Placement place : piece.places()) {
					int width = piece.width(place.turns()), depth = piece.width(place.turns() + 1), size = width * depth;
					if (size < least && x > place.dx() && x < place.dx() + width - 1 && z > place.dz() && z < place.dz() + depth - 1) {
						best = piece.id().substring("capitol_".length());
						least = size;
					}
				}
			}
			return best;
		}

		/** The marks of one piece by their own names, in the site frame. */
		Map<String, Spot> marksOf(String piece) {
			String prefix = markPrefix(piece);
			Map<String, Spot> found = new LinkedHashMap<>();
			for (Map.Entry<String, Spot> entry : markers.entrySet()) {
				// The spot before the building's own door is for people who are shown the way and no part of the ring.
				if (entry.getKey().startsWith(prefix) && !entry.getKey().equals(prefix + "door")) {
					found.put(entry.getKey().substring(prefix.length()), entry.getValue());
				}
			}
			return found;
		}

		/** Where the doorway hall stands: the corner of its footprint in the site frame and the turns it was given. Null when it is not laid. */
		@Nullable Placement hallPlacement() {
			for (Piece piece : pieces) {
				if (piece.id().equals(DOORWAY_HALL)) {
					return piece.places().isEmpty() ? null : piece.places().getFirst();
				}
			}
			return null;
		}

		/** What the doorway hall hands to whatever builds the doorway: its marks and the one copy it may dial. */
		Doorway doorway() {
			return new Doorway(DOORWAY_COPY, marksOf(DOORWAY_HALL));
		}
	}

	/** The marks of the doorway hall (ring mount and slots, segments, leaves, desk, coolant and cable) and the copy it leads to. */
	record Doorway(String copy, Map<String, Spot> marks) {
	}

	/** Marks are named {@code piece.mark} with the {@code capitol_} of the piece left off: {@code practice_yard.fight_centre}. */
	static String markPrefix(String piece) {
		return (piece.startsWith("capitol_") ? piece.substring("capitol_".length()) : piece) + ".";
	}

	private CapitolSite() {
	}

	/** Where a column of a spec lands inside its footprint after {@code turns} quarter turns clockwise, as {@code Placer.turn} does. */
	static int[] turn(int sizeX, int sizeZ, int turns, int x, int z) {
		return switch (turns & 3) {
			case 1 -> new int[] {sizeZ - 1 - z, x};
			case 2 -> new int[] {sizeX - 1 - x, sizeZ - 1 - z};
			case 3 -> new int[] {z, sizeX - 1 - x};
			default -> new int[] {x, z};
		};
	}

	/** The compass name of {@code facing} after {@code turns} quarter turns clockwise. */
	static String turnFacing(String facing, int turns) {
		String[] order = {"north", "east", "south", "west"};
		for (int i = 0; i < 4; i++) {
			if (order[i].equals(facing)) {
				return order[(i + turns) & 3];
			}
		}
		return facing;
	}

	/** Reads every piece through {@code source}, which answers with the parsed spec of an id. */
	static Layout parse(Function<String, JsonObject> source) {
		List<Piece> pieces = new ArrayList<>();
		Map<String, Spot> stations = new LinkedHashMap<>();
		Map<String, Spot> markers = new LinkedHashMap<>();
		List<Pos> planters = new ArrayList<>();
		List<Pos> accents = new ArrayList<>();
		List<Pos> lights = new ArrayList<>();
		List<Runner> runners = new ArrayList<>();
		List<List<Pos>> streets = new ArrayList<>();
		List<Sign> signs = new ArrayList<>();
		int[] lamps = {};
		@Nullable Pos spawn = null;
		int[] level = {-60, -50, 60, 68};
		int skirt = 8;
		int round = 0;
		for (String id : PIECES) {
			JsonObject spec = source.apply(id);
			JsonObject site = spec.getAsJsonObject("site");
			if (site == null) {
				throw new IllegalArgumentException(id + " has no site block");
			}
			JsonArray size = spec.getAsJsonArray("size");
			List<Placement> places = new ArrayList<>();
			for (JsonElement each : site.getAsJsonArray("place")) {
				JsonArray p = each.getAsJsonArray();
				places.add(new Placement(p.get(0).getAsInt(), p.get(1).getAsInt(), p.get(2).getAsInt()));
			}
			Piece piece = new Piece(id, site.get("mode").getAsString().equals("skin"), size.get(0).getAsInt(), size.get(1).getAsInt(),
				size.get(2).getAsInt(), site.has("sink") ? site.get("sink").getAsInt() : 0, List.copyOf(places));
			int sink = piece.sink();
			pieces.add(piece);
			// Anchors are written for the first copy of a piece, so only a piece placed once may carry any.
			Placement first = places.getFirst();
			if (site.has("stations")) {
				for (Map.Entry<String, JsonElement> entry : site.getAsJsonObject("stations").entrySet()) {
					JsonArray a = entry.getValue().getAsJsonArray();
					int[] at = turn(piece.sizeX(), piece.sizeZ(), first.turns(), a.get(0).getAsInt(), a.get(2).getAsInt());
					Spot spot = new Spot(entry.getKey(), first.dx() + at[0], a.get(1).getAsInt() - sink, first.dz() + at[1],
						turnFacing(a.get(3).getAsString(), first.turns()));
					if (stations.put(entry.getKey(), spot) != null) {
						throw new IllegalArgumentException("station " + entry.getKey() + " has two anchors");
					}
				}
			}
			// Named places for the tutorial and the like. Unlike a station a marker is only a position and a way to face.
			if (site.has("markers")) {
				for (Map.Entry<String, JsonElement> entry : site.getAsJsonObject("markers").entrySet()) {
					JsonArray a = entry.getValue().getAsJsonArray();
					int[] at = turn(piece.sizeX(), piece.sizeZ(), first.turns(), a.get(0).getAsInt(), a.get(2).getAsInt());
					markers.put(entry.getKey(), new Spot(entry.getKey(), first.dx() + at[0], a.get(1).getAsInt() - sink, first.dz() + at[1],
						turnFacing(a.size() > 3 ? a.get(3).getAsString() : "south", first.turns())));
				}
			}
			// Marks are drawn into the spec itself, in the piece's own frame, and are named after their piece.
			for (JsonObject marks : new JsonObject[] {spec.getAsJsonObject("marks"), site.getAsJsonObject("marks")}) {
				if (marks == null) {
					continue;
				}
				for (Map.Entry<String, JsonElement> entry : marks.entrySet()) {
					JsonArray a = entry.getValue().getAsJsonArray();
					int[] at = turn(piece.sizeX(), piece.sizeZ(), first.turns(), a.get(0).getAsInt(), a.get(2).getAsInt());
					markers.put(markPrefix(id) + entry.getKey(), new Spot(entry.getKey(), first.dx() + at[0], a.get(1).getAsInt() - sink,
						first.dz() + at[1], turnFacing(a.size() > 3 ? a.get(3).getAsString() : "south", first.turns())));
				}
			}
			if (site.has("signs")) {
				for (JsonElement each : site.getAsJsonArray("signs")) {
					JsonArray a = each.getAsJsonArray();
					int[] at = turn(piece.sizeX(), piece.sizeZ(), first.turns(), a.get(0).getAsInt(), a.get(2).getAsInt());
					List<String> lines = new ArrayList<>();
					for (int i = 3; i < a.size(); i++) {
						lines.add(a.get(i).getAsString());
					}
					signs.add(new Sign(new Pos(first.dx() + at[0], a.get(1).getAsInt() - sink, first.dz() + at[1]), List.copyOf(lines)));
				}
			}
			// Four numbers for each: x, y and z in the site frame and how bright it is.
			if (site.has("lamps")) {
				JsonArray a = site.getAsJsonArray("lamps");
				lamps = new int[a.size()];
				for (int i = 0; i < lamps.length; i++) {
					lamps[i] = a.get(i).getAsInt();
				}
			}
			// Lines of x and z in the site frame. Two lines meet where they share a corner.
			if (site.has("streets")) {
				for (JsonElement each : site.getAsJsonArray("streets")) {
					List<Pos> line = new ArrayList<>();
					for (JsonElement corner : each.getAsJsonArray()) {
						JsonArray a = corner.getAsJsonArray();
						line.add(new Pos(a.get(0).getAsInt(), 1, a.get(1).getAsInt()));
					}
					streets.add(List.copyOf(line));
				}
			}
			if (site.has("spawn")) {
				JsonArray a = site.getAsJsonArray("spawn");
				int[] at = turn(piece.sizeX(), piece.sizeZ(), first.turns(), a.get(0).getAsInt(), a.get(2).getAsInt());
				spawn = new Pos(first.dx() + at[0], a.get(1).getAsInt() - sink, first.dz() + at[1]);
			}
			if (site.has("level")) {
				JsonArray a = site.getAsJsonArray("level");
				level = new int[] {a.get(0).getAsInt(), a.get(1).getAsInt(), a.get(2).getAsInt(), a.get(3).getAsInt()};
			}
			if (site.has("round")) {
				round = site.get("round").getAsInt();
			}
			if (site.has("skirt")) {
				skirt = site.get("skirt").getAsInt();
			}
			if (site.has("season")) {
				JsonObject season = site.getAsJsonObject("season");
				read(season, "planters", piece, first, planters);
				read(season, "accents", piece, first, accents);
				read(season, "lights", piece, first, lights);
				if (season.has("runners")) {
					for (JsonElement each : season.getAsJsonArray("runners")) {
						JsonArray a = each.getAsJsonArray();
						int[] low = turn(piece.sizeX(), piece.sizeZ(), first.turns(), a.get(0).getAsInt(), a.get(2).getAsInt());
						int[] high = turn(piece.sizeX(), piece.sizeZ(), first.turns(), a.get(3).getAsInt(), a.get(4).getAsInt());
						runners.add(new Runner(first.dx() + Math.min(low[0], high[0]), a.get(1).getAsInt() - sink, first.dz() + Math.min(low[1], high[1]),
							first.dx() + Math.max(low[0], high[0]), first.dz() + Math.max(low[1], high[1])));
					}
				}
			}
		}
		if (spawn == null) {
			throw new IllegalArgumentException("no piece names the spawn");
		}
		return new Layout(List.copyOf(pieces), List.copyOf(stations.values()), spawn, level, round, skirt, List.copyOf(planters),
			List.copyOf(accents), List.copyOf(lights), List.copyOf(runners), Map.copyOf(markers), List.copyOf(streets), List.copyOf(signs), lamps);
	}

	private static void read(JsonObject season, String key, Piece piece, Placement first, List<Pos> into) {
		if (!season.has(key)) {
			return;
		}
		for (JsonElement each : season.getAsJsonArray(key)) {
			JsonArray a = each.getAsJsonArray();
			int[] at = turn(piece.sizeX(), piece.sizeZ(), first.turns(), a.get(0).getAsInt(), a.get(2).getAsInt());
			into.add(new Pos(first.dx() + at[0], a.get(1).getAsInt() - piece.sink(), first.dz() + at[1]));
		}
	}
}
