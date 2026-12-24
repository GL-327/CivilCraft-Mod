package com.civilcraft.world.labs;

import java.util.ArrayList;
import java.util.List;
import java.util.SplittableRandom;
import java.util.stream.Stream;

/**
 * How a lab city is laid out, worked out from its seed alone. An avenue runs from the gatehouse in the north to the ring hall in the
 * south. Rows of lots line both sides of it with their fronts to it, a square lies between the rows and a tower stands at each corner of
 * the fence. Where the ring hall is gone a crater lies in its place. The city stands on terraces, one for the gate, one for each row, one
 * for the square and one for the hall, with a slope between each two.
 *
 * <p>Positions are corners in blocks from the city's middle, before the whole of it is turned. Every piece is drawn with its front to the
 * north.
 */
public final class CityPlan {
	/** A piece as the spec has it. */
	public record Piece(String spec, int sizeX, int sizeZ) {
	}

	/** A piece put down: its corner, how many quarter turns clockwise, its footprint once turned and the terrace it stands on. */
	public record Placed(String spec, int x, int z, int rotation, int width, int depth, int terrace) {
		public int centreX() {
			return x + width / 2;
		}

		public int centreZ() {
			return z + depth / 2;
		}

		/** The same piece when the whole city is turned this many quarter turns round its middle. */
		Placed turned(int turns) {
			int[] box = CityPlan.turned(turns, x, z, width, depth);
			return new Placed(spec, box[0], box[1], rotation + turns & 3, box[2], box[3], terrace);
		}

		boolean covers(int atX, int atZ, int round) {
			return atX >= x - round && atX < x + width + round && atZ >= z - round && atZ < z + depth + round;
		}
	}

	/** A stretch of the city that lies on one level: its first and its last row of blocks. {@code lots} when buildings line the avenue there. */
	public record Terrace(int from, int to, boolean lots) {
	}

	/**
	 * A whole city. {@code street} is what stands and lies about on the avenue. {@code from} and {@code to} are its first and last row, the
	 * avenue runs from one row to another and the fence closes the city at {@code fenceFrom} and {@code fenceTo}.
	 */
	public record City(List<Placed> pieces, List<Placed> street, List<Terrace> terraces, int from, int to, int avenueFrom, int avenueTo, int fenceFrom, int fenceTo, boolean hall) {
		/** The one piece with this drawing, or null. */
		@org.jspecify.annotations.Nullable Placed piece(Piece piece) {
			return pieces.stream().filter(each -> each.spec().equals(piece.spec())).findFirst().orElse(null);
		}
	}

	static final Piece GATE = new Piece("lab_city_gate", 71, 27);
	static final Piece SQUARE = new Piece("lab_city_square", 71, 45);
	static final Piece RING_HALL = new Piece("lab_city_ringhall", 95, 72);
	static final Piece CRATER = new Piece("lab_city_crater", 95, 72);
	static final Piece TOWER = new Piece("lab_city_tower", 17, 17);
	private static final int LOT_WIDE = 56;
	private static final int LOT_DEEP = 48;
	/** What a lot can hold. No city has the same one twice. */
	static final List<Piece> LOTS = List.of(lot("office"), lot("dormitory"), lot("canteen"), lot("workshop"), lot("store"), lot("generator"), lot("yard"), lot("greenhouse"),
		lot("clinic"), lot("control"));
	/** A street lamp reaches from the back of the pavement over it. The other one no longer works. */
	static final Piece LAMP = new Piece("lab_city_lamp", 3, 4);
	static final Piece LAMP_OUT = new Piece("lab_city_lamp_out", 3, 4);
	/** What stands between two lamps with its back to the lots. */
	static final List<Piece> SEATS = List.of(new Piece("lab_city_bench", 5, 2), new Piece("lab_city_planter", 5, 2), new Piece("lab_city_signs", 5, 2), new Piece("lab_city_crates", 5, 2));
	/** What was left standing in the road. */
	static final List<Piece> CARS = List.of(new Piece("lab_city_van", 5, 9), new Piece("lab_city_bus", 5, 15), new Piece("lab_city_cart", 5, 7));
	/** The avenue runs along x 0 and reaches this far to either side: road, kerb and pavement. */
	static final int AVENUE = 7;
	/** The road alone. */
	static final int ROAD = 4;
	/** From the avenue to the lots. */
	static final int VERGE = 1;
	/** Between two terraces. A path runs across here and the avenue climbs from one level to the next. */
	static final int SLOPE = 8;
	/** How far the middle of the fence is from the avenue. It passes outside the lots and the towers stand on its corners. */
	static final int FENCE = 66;
	private static final int TOWER_HALF = 8;
	/** The most the city reaches to either side: its towers. */
	static final int HALF = FENCE + TOWER_HALF;
	/** The row of the gatehouse the fence comes out of and how far behind the hall it closes. */
	private static final int FENCE_FRONT = 13;
	private static final int FENCE_BACK = 3;
	/** Along the front of a lot nothing stands in this stretch: its main door is behind it. */
	static final int DOOR_FROM = 18;
	static final int DOOR_TO = 37;
	/** The middles of the lamps along a lot and of what stands between them. */
	private static final int[] LAMPS = {4, 14, 41, 51};
	private static final int[] BETWEEN = {9, 46};
	/** One city in this many has a ring hall. */
	static final int HALL_ONE_IN = 3;

	private CityPlan() {
	}

	private static Piece lot(String kind) {
		return new Piece("lab_city_" + kind, LOT_WIDE, LOT_DEEP);
	}

	/** Every drawing a city is made of. */
	static List<Piece> all() {
		List<Piece> all = new ArrayList<>(List.of(GATE, SQUARE, RING_HALL, CRATER, TOWER, LAMP, LAMP_OUT));
		all.addAll(LOTS);
		all.addAll(SEATS);
		all.addAll(CARS);
		return all;
	}

	/** Whether a drawing is one of the things in the street of a city. They go down with it and are no places of their own. */
	public static boolean inStreet(String spec) {
		return Stream.of(List.of(LAMP, LAMP_OUT), SEATS, CARS).flatMap(List::stream).anyMatch(piece -> piece.spec().equals(spec));
	}

	/** Whether a city with this seed has the ring hall. */
	static boolean hasHall(long seed) {
		return new SplittableRandom(seed ^ 0x2C17_0000_0000_0005L).nextInt(HALL_ONE_IN) == 0;
	}

	public static City layout(long seed) {
		SplittableRandom random = new SplittableRandom(seed);
		List<Piece> pool = new ArrayList<>(LOTS);
		for (int i = pool.size() - 1; i > 0; i--) {
			int j = random.nextInt(i + 1);
			Piece swap = pool.get(i);
			pool.set(i, pool.get(j));
			pool.set(j, swap);
		}
		int rows = 2 + random.nextInt(2);
		int before = rows == 2 ? 1 : 1 + random.nextInt(2);
		boolean hall = hasHall(seed);
		List<Placed> placed = new ArrayList<>();
		List<Terrace> terraces = new ArrayList<>();
		int z = 0;
		placed.add(across(GATE, z, terraces.size()));
		terraces.add(new Terrace(z, z + GATE.sizeZ() - 1, false));
		z += GATE.sizeZ();
		int avenueFrom = z;
		z += SLOPE;
		for (int row = 0; row < rows; row++) {
			if (row == before) {
				placed.add(across(SQUARE, z, terraces.size()));
				terraces.add(new Terrace(z, z + SQUARE.sizeZ() - 1, false));
				z += SQUARE.sizeZ() + SLOPE;
			}
			// The front of a western lot looks east and that of an eastern one west, so both are as long along the avenue as they are wide.
			placed.add(new Placed(pool.get(row * 2).spec(), -AVENUE - VERGE - LOT_DEEP, z, 1, LOT_DEEP, LOT_WIDE, terraces.size()));
			placed.add(new Placed(pool.get(row * 2 + 1).spec(), AVENUE + VERGE + 1, z, 3, LOT_DEEP, LOT_WIDE, terraces.size()));
			terraces.add(new Terrace(z, z + LOT_WIDE - 1, true));
			z += LOT_WIDE + SLOPE;
		}
		int avenueTo = z - 1;
		Piece end = hall ? RING_HALL : CRATER;
		placed.add(across(end, z, terraces.size()));
		terraces.add(new Terrace(z, z + end.sizeZ() - 1 + FENCE_BACK + TOWER_HALF, false));
		int back = z + end.sizeZ() - 1 + FENCE_BACK;
		for (int side : new int[] {-1, 1}) {
			placed.add(new Placed(TOWER.spec(), side * FENCE - TOWER_HALF, FENCE_FRONT - TOWER_HALF, 0, TOWER.sizeX(), TOWER.sizeZ(), 0));
			placed.add(new Placed(TOWER.spec(), side * FENCE - TOWER_HALF, back - TOWER_HALF, 2, TOWER.sizeX(), TOWER.sizeZ(), terraces.size() - 1));
		}
		// Everything moves so that the middle row is nought.
		int last = back + TOWER_HALF;
		int middle = (last + 1) / 2;
		List<Terrace> levels = terraces.stream().map(terrace -> new Terrace(terrace.from() - middle, terrace.to() - middle, terrace.lots())).toList();
		return new City(placed.stream().map(piece -> new Placed(piece.spec(), piece.x(), piece.z() - middle, piece.rotation(), piece.width(), piece.depth(), piece.terrace())).toList(),
			street(random, levels), levels, -middle, last - middle, avenueFrom - middle, avenueTo - middle, FENCE_FRONT - middle, back - middle, hall);
	}

	/** Lamps, what stands between them and what was left in the road. All of it stands on level ground along the lots. */
	private static List<Placed> street(SplittableRandom random, List<Terrace> terraces) {
		List<Placed> street = new ArrayList<>();
		for (int i = 0; i < terraces.size(); i++) {
			Terrace terrace = terraces.get(i);
			if (!terrace.lots()) {
				continue;
			}
			for (int side : new int[] {-1, 1}) {
				for (int lamp : LAMPS) {
					street.add(beside(random.nextInt(3) == 0 ? LAMP_OUT : LAMP, side, terrace.from() + lamp, i));
				}
				for (int seat : BETWEEN) {
					street.add(beside(SEATS.get(random.nextInt(SEATS.size())), side, terrace.from() + seat, i));
				}
			}
			// One lane has something in it more often than not and the other now and then, never at the same height, so there is always a way past.
			int lane = random.nextInt(2) * 2 - 1;
			int split = LOT_WIDE / 2;
			for (int half = 0; half < 2; half++) {
				if (random.nextInt(3) < 2 - half) {
					Piece car = CARS.get(random.nextInt(CARS.size()));
					int z = terrace.from() + half * split + random.nextInt(split - car.sizeZ());
					street.add(new Placed(car.spec(), lane < 0 ? -ROAD : ROAD - car.sizeX() + 1, z, random.nextInt(2) * 2, car.sizeX(), car.sizeZ(), i));
				}
				lane = -lane;
			}
		}
		return street;
	}

	/** Something on the pavement with its back to the lots and its front to the road. {@code middle} is the row of its middle. */
	private static Placed beside(Piece piece, int side, int middle, int terrace) {
		int deep = piece.sizeZ();
		return new Placed(piece.spec(), side < 0 ? -AVENUE - VERGE : AVENUE + VERGE - deep + 1, middle - piece.sizeX() / 2, side < 0 ? 1 : 3, deep, piece.sizeX(), terrace);
	}

	/** A piece that lies across the avenue. */
	private static Placed across(Piece piece, int z, int terrace) {
		return new Placed(piece.spec(), -(piece.sizeX() / 2), z, 0, piece.sizeX(), piece.sizeZ(), terrace);
	}

	/** A box when everything is turned clockwise round the middle: its new corner, width and depth. */
	static int[] turned(int turns, int x, int z, int width, int depth) {
		return switch (turns & 3) {
			case 1 -> new int[] {-z - depth + 1, x, depth, width};
			case 2 -> new int[] {-x - width + 1, -z - depth + 1, width, depth};
			case 3 -> new int[] {z, -x - width + 1, depth, width};
			default -> new int[] {x, z, width, depth};
		};
	}

	/** One block when everything is turned clockwise round the middle. */
	static int[] turned(int turns, int x, int z) {
		return switch (turns & 3) {
			case 1 -> new int[] {-z, x};
			case 2 -> new int[] {-x, -z};
			case 3 -> new int[] {z, -x};
			default -> new int[] {x, z};
		};
	}
}
