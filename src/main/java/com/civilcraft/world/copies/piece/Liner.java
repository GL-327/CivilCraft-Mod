package com.civilcraft.world.copies.piece;

import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Scene;
import com.civilcraft.vfx.Xf;
import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.land.Column;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.Display;
import net.minecraft.world.level.block.state.BlockState;

/**
 * The liner of B12 The Maiden Voyage, as the brochure drew her: 900 long and 100 wide, ten decks and a sun deck, four funnels, a
 * glass dome over the grand staircase and her port side open as a cutaway with a label hanging in the air by each room. She is
 * worked out one column at a time. Her bow points east. The cabins have iron doors and are opened with keys. Not yet compiled or
 * walked: see the notes the author left with it.
 */
public final class Liner {
	public static final int LENGTH = 900;
	public static final int BEAM = 100;
	/** The waterline, above the piece's ground. */
	public static final int WATER = 14;
	/** Heights of the ten deck floors above the ground, and of the sun deck. */
	public static final int[] FLOOR = {4, 16, 28, 40, 52, 64, 76, 88, 100, 112};
	public static final int SUN = 124;
	public static final int FUNNEL_TOP = 194;
	public static final int TOP = 236;
	public static final int[] FUNNEL = {300, 370, 440, 510};
	/** Where the stern, aft, midships, forward, fore and bow blocks start. */
	static final int[] ZONE = {0, 90, 270, 540, 680, 830, 900};
	static final int CUT0 = 24;
	static final int CUT1 = 810;
	/** The boarding place on the port side, along the hull. */
	public static final int GANGWAY = 610;
	/** The landing stage runs this far out from the port side of the hull to the isle people come ashore on. */
	public static final int PIER_END = 160;
	/** The isle's middle, how far out from the ship's axis, and its radius. The people sent come out on it. */
	public static final int ISLE_Z = 178;
	public static final int ISLE_R = 44;

	enum Room {
		CABIN, STEER, BOILER, ENGINE, VOID, STORES, BATH, HOLD, EMBARK, GYM, GALLEY, POST, SALOON, BALLROOM, STAIRS, LIBRARY, PROM, CREW
	}

	private static final Room[][] PLAN = {
		{Room.STEER, Room.BOILER, Room.ENGINE, Room.BATH, Room.STORES, Room.HOLD},
		{Room.CABIN, Room.CABIN, Room.VOID, Room.EMBARK, Room.CABIN, Room.CREW},
		{Room.CABIN, Room.CABIN, Room.VOID, Room.GYM, Room.CABIN, Room.CREW},
		{Room.CABIN, Room.CABIN, Room.GALLEY, Room.POST, Room.CABIN, Room.CREW},
		{Room.CABIN, Room.CABIN, Room.SALOON, Room.STAIRS, Room.CABIN, Room.CREW},
		{Room.CABIN, Room.CABIN, Room.VOID, Room.STAIRS, Room.CABIN, Room.CREW},
		{Room.CABIN, Room.CABIN, Room.BALLROOM, Room.STAIRS, Room.CABIN, Room.CREW},
		{Room.CABIN, Room.CABIN, Room.VOID, Room.STAIRS, Room.CABIN, Room.CREW},
		{Room.CABIN, Room.CABIN, Room.LIBRARY, Room.STAIRS, Room.CABIN, Room.CREW},
		{Room.PROM, Room.PROM, Room.PROM, Room.PROM, Room.PROM, Room.PROM},
	};

	/** A stair well: two flights in a U with a landing, six steps up and then six more, one deck for every pair. */
	record Well(int u0, int lane, int gap, int landing) {
		int length() {
			return 6 + landing;
		}

		int width() {
			return 2 * lane + gap;
		}
	}

	static final Well[] WELLS = {new Well(34, 4, 2, 2), new Well(146, 4, 2, 2), new Well(262, 4, 2, 2), new Well(584, 6, 2, 4), new Well(762, 4, 2, 2)};
	static final Well GRAND = WELLS[3];
	static final int OPEN_AFTER = 4;
	static final int OPEN_SIDE = 3;
	static final int DOME_U = 591;

	private Liner() {
	}

	/** A label hanging in the air. */
	public record Label(String text, BlockPos at) {
	}

	/** How high the isle's top is above the ground, the same as the first deck's floor. */
	static final int ISLE_TOP = FLOOR[1];

	/** The height of the isle above the ground {@code e} blocks in from its rim: a beach that climbs to a level top. */
	static int isleHeight(double e) {
		return e < 0 ? 0 : Math.min(ISLE_TOP, (int) Math.ceil(e * 0.9));
	}

	/** The height the isle stands at over a column of the world, or -1 off it. For a land to report as its surface. */
	public static int isleSurface(SetPiece piece, int x, int z) {
		double dx = x + 0.5 - (piece.x - LENGTH / 2 + GANGWAY + 0.5), dz = z + 0.5 - (piece.z - ISLE_Z + 0.5), e = ISLE_R - Math.hypot(dx, dz);
		return e < 0 ? -1 : piece.base + isleHeight(e);
	}

	/** The liner on a copy's sea, her middle picked from the seed, her ground (the sea bed under her) at {@code base}. */
	public static SetPiece liner(long seed, int base) {
		int[] at = SetPiece.spot(seed, 12, 700, 1100);
		return liner(at[0], at[1], base);
	}

	public static SetPiece liner(int x, int z, int base) {
		Mat m = new Mat();
		int px = x - LENGTH / 2 + GANGWAY;
		List<Label> labels = labels(x, z, base);
		List<BlockPos> cranks = new ArrayList<>();
		for (int fu : FUNNEL) {
			for (int side : new int[] {-1, 1}) {
				cranks.add(new BlockPos(x - LENGTH / 2 + fu, base + FLOOR[0] + 6, z + side * 22));
			}
		}
		return SetPiece.at("The Maiden Voyage", x, z, base).apron(64)
			.add(Strip.hull(x - LENGTH / 2, z, x + LENGTH / 2, z, BEAM, 130, 70).reaches(0, TOP).section((c, at) -> hull(c, at, m)))
			.add(new Strip(px, z - 51, px, z - PIER_END, 12).reaches(0, FLOOR[1] + 3).section((c, at) -> pontoon(c, at, m)))
			.add(Ring.whole(px, z - ISLE_Z, ISLE_R, ISLE_R).reaches(0, ISLE_TOP + 12).section((c, at) -> isle(c, at, m)))
			.zone("isle", GANGWAY - LENGTH / 2, FLOOR[1] + 1, -ISLE_Z)
			.zone("subject", 560 - LENGTH / 2, FLOOR[1] + 1, -10)
			.zone("thin", 604 - LENGTH / 2, FLOOR[0], -14)
			.zone("post", 120 - LENGTH / 2, FLOOR[3] + 1, -42)
			.zone("saloon", 405 - LENGTH / 2, FLOOR[4] + 1, 0)
			.zone("gangway", GANGWAY - LENGTH / 2, FLOOR[1] + 1, -48)
			.mover(Mover.at(1, labels.stream().map(Label::at).toList(), (scene, spot) -> {
				for (Label label : labels) {
					if (label.at().equals(spot)) {
						scene.add(Displays.billboard(Displays.fullBright(Displays.text(Component.literal(label.text()), Xf.at(0, 0, 0).scale(4f))),
							Display.BillboardConstraints.CENTER));
					}
				}
			}))
			.mover(Mover.at(2, cranks, (scene, spot) -> turn(scene, m)))
			.build();
	}

	private static void turn(Scene scene, Mat m) {
		var bar = scene.add(Displays.block(m.iron, Xf.at(0, 0, 0).scale(0.9f, 5f, 0.9f).centered()));
		var pin = scene.add(Displays.block(m.copper, Xf.at(0, 2, 0).scale(1.4f).centered()));
		int[] step = {0};
		scene.every(10, () -> {
			step[0] += 1;
			float a = step[0] * 30f;
			scene.tween(bar, Xf.at(0, 0, 0).rotX(a).scale(0.9f, 5f, 0.9f).centered(), 10);
			double r = Math.toRadians(a);
			scene.tween(pin, Xf.at(0, Math.cos(r) * 2.4, Math.sin(r) * 2.4).scale(1.4f).centered(), 10);
		});
	}

	static List<Label> labels(int x, int z, int base) {
		int x0 = x - LENGTH / 2;
		List<Label> out = new ArrayList<>();
		String[][] rows = {
			{"Engines", "405", "0", "20"}, {"Boiler Rooms", "180", "0", "11"}, {"Swimming Bath", "644", "0", "11"}, {"Embarkation", "610", "0", "26"},
			{"Purser's Office", "560", "10", "26"}, {"Gymnasium", "610", "0", "38"}, {"Galley", "405", "0", "50"}, {"Post Office", "610", "0", "50"},
			{"Dining Saloon", "405", "0", "66"}, {"Ballroom", "405", "0", "90"}, {"Grand Staircase", "591", "0", "86"}, {"Library", "405", "0", "110"},
			{"Palm Court", "405", "0", "122"}, {"Promenade Deck", "700", "0", "122"}, {"Third Class", "200", "-20", "26"}, {"Second Class", "200", "-20", "50"},
			{"First Class", "200", "-20", "86"}, {"Bridge", "721", "0", "139"}, {"Crew", "860", "0", "40"}, {"Boarding Now", "610", "-178", "26"}};
		for (String[] r : rows) {
			out.add(new Label(r[0], new BlockPos(x0 + Integer.parseInt(r[1]), base + Integer.parseInt(r[3]), z + Integer.parseInt(r[2]))));
		}
		return out;
	}

	// blocks

	private static final class Mat {
		final BlockState air = Blk.of("air"), black = Blk.of("black_concrete"), red = Blk.of("red_concrete"), white = Blk.of("white_concrete"),
			glass = Blk.of("glass"), pane = Blk.of("glass_pane"), lamp = Blk.of("sea_lantern"), hang = Blk.of("lantern[hanging=true]"),
			lantern = Blk.of("lantern"), bars = Blk.of("iron_bars"), chain = Blk.of("iron_chain"), plank = Blk.of("spruce_planks"),
			dark = Blk.of("dark_oak_planks"), birch = Blk.of("birch_planks"), oak = Blk.of("oak_planks"), fence = Blk.of("dark_oak_fence"),
			sfence = Blk.of("spruce_fence"), quartz = Blk.of("smooth_quartz"), pillar = Blk.of("quartz_pillar[axis=y]"), andesite = Blk.of("polished_andesite"),
			iron = Blk.of("iron_block"), copper = Blk.of("copper_block"), cut = Blk.of("cut_copper"), gold = Blk.of("gold_block"),
			barrel = Blk.of("barrel[facing=up]"), shelf = Blk.of("bookshelf"), carpetRed = Blk.of("red_carpet"), carpetBlue = Blk.of("blue_carpet"),
			carpetGreen = Blk.of("green_carpet"), water = Blk.of("water"), tileA = Blk.of("white_glazed_terracotta"), tileB = Blk.of("light_blue_glazed_terracotta"),
			sand = Blk.of("sandstone"), furnace = Blk.of("furnace[facing=west,lit=true]"), blast = Blk.of("blast_furnace[facing=north,lit=true]"),
			smoker = Blk.of("smoker[facing=north,lit=true]"), cauldron = Blk.of("cauldron"), stone = Blk.of("smooth_stone"), hay = Blk.of("hay_block[axis=y]"),
			fern = Blk.of("potted_fern"), plate = Blk.of("light_weighted_pressure_plate"), jungle = Blk.of("jungle_log[axis=y]"),
			leaves = Blk.of("jungle_leaves[persistent=true]"), mast = Blk.of("stripped_spruce_log[axis=y]"), yard = Blk.of("spruce_log[axis=z]"),
			shroom = Blk.of("shroomlight"), smokeA = Blk.of("white_concrete"), smokeB = Blk.of("light_gray_concrete"), lectern = Blk.of("lectern[facing=west]"),
			chart = Blk.of("cartography_table"), brown = Blk.of("brown_wool"), jukebox = Blk.of("jukebox"),
			doorIron = Blk.of("iron_door[facing=south,half=lower,hinge=left,open=false]"), doorIronTop = Blk.of("iron_door[facing=south,half=upper,hinge=left,open=false]"),
			doorOak = Blk.of("oak_door[facing=south,half=lower,hinge=left,open=false]"), doorOakTop = Blk.of("oak_door[facing=south,half=upper,hinge=left,open=false]"),
			chairE = Blk.of("oak_stairs[facing=east]"), chairW = Blk.of("oak_stairs[facing=west]"), chairN = Blk.of("oak_stairs[facing=north]"),
			chairS = Blk.of("oak_stairs[facing=south]"), longChairN = Blk.of("birch_stairs[facing=north]"), longChairS = Blk.of("birch_stairs[facing=south]"),
			rod = Blk.of("lightning_rod[facing=up]"), ladder = Blk.of("ladder[facing=east]"), shelfLow = Blk.of("chiseled_bookshelf[facing=north]"), stepE = Blk.of("spruce_stairs[facing=east]"), stepW = Blk.of("spruce_stairs[facing=west]"),
			deckChair = Blk.of("birch_stairs[facing=west]"), crate = Blk.of("spruce_planks"), step = Blk.of("spruce_stairs[facing=south]"), sandBlock = Blk.of("sand"), grass = Blk.of("grass_block");
	}

	// lookups

	static int zoneOf(int iu) {
		for (int i = 0; i < 6; i++) {
			if (iu < ZONE[i + 1]) {
				return i;
			}
		}
		return 5;
	}

	static Room room(int d, int iu) {
		return PLAN[Math.min(d, 9)][zoneOf(iu)];
	}

	static boolean hasFloor(int d, int iu) {
		return room(d, iu) != Room.VOID;
	}

	static Well wellAt(int iu, int ia) {
		for (Well w : WELLS) {
			if (iu >= w.u0() && iu < w.u0() + w.length() && ia >= -w.width() / 2 && ia < w.width() - w.width() / 2) {
				return w;
			}
		}
		return null;
	}

	/** The grand staircase's opening in the floors above the foyer. */
	static boolean opening(int d, int iu, int ia) {
		return d >= 5 && iu >= GRAND.u0() && iu < GRAND.u0() + GRAND.length() + OPEN_AFTER && ia >= -GRAND.width() / 2 - OPEN_SIDE
			&& ia < GRAND.width() - GRAND.width() / 2 + OPEN_SIDE;
	}

	/** Whether the floor of deck {@code d} (10 is the sun deck) is cut away here. */
	static boolean hole(int d, int iu, int ia) {
		return d >= 1 && wellAt(iu, ia) != null || opening(d, iu, ia);
	}

	/** How deep the gallery is that runs round a hall two decks high, on the deck that has no floor over it. */
	static final int GALLERY = 6;

	/** Whether a column of a hall with no floor on this deck is a gallery: the first blocks from a room that has one. */
	static boolean gallery(int d, int iu) {
		if (room(d, iu) != Room.VOID) {
			return false;
		}
		int z = zoneOf(iu), lo = ZONE[z], hi = ZONE[z + 1];
		return z > 0 && hasFloor(d, lo - 1) && iu < lo + GALLERY || z < 5 && hasFloor(d, hi) && iu >= hi - GALLERY;
	}

	/** Whether this column is the edge of a gallery, where the rail stands. */
	static boolean galleryRail(int d, int iu) {
		if (room(d, iu) != Room.VOID) {
			return false;
		}
		int z = zoneOf(iu), lo = ZONE[z], hi = ZONE[z + 1];
		return z > 0 && hasFloor(d, lo - 1) && iu == lo + GALLERY - 1 || z < 5 && hasFloor(d, hi) && iu == hi - GALLERY;
	}

	static boolean cross(int iu) {
		for (Well w : WELLS) {
			if (iu >= w.u0() - 3 && iu < w.u0() + w.length() + 3) {
				return true;
			}
		}
		return false;
	}

	static int hash(int a, int b, int c) {
		int h = a * 374761393 + b * 668265263 + c * 1274126177;
		h = (h ^ (h >>> 13)) * 1103515245;
		return (h ^ (h >>> 16)) & 0x7fffffff;
	}

	/** Which way the bed points: toward the back wall of its cabin, which is farther from the side. */
	private static String toward(boolean port) {
		return port ? "south" : "north";
	}

	// one column

	private static final class Cell {
		final Column c;
		final Mat m;
		final int y0;
		final int iu;
		final int ia;
		final int sd;
		final double w;
		final double s;
		final double e;
		final double ac;
		final boolean port;
		final boolean cut;

		Cell(Column c, At at, Mat m) {
			this.c = c;
			this.m = m;
			this.y0 = at.base;
			this.iu = (int) Math.floor(at.u);
			this.w = at.width;
			double across = at.v - w / 2;
			this.ia = (int) Math.floor(across + 0.5);
			this.ac = Math.abs(across);
			this.s = Math.min(at.v, w - at.v);
			this.sd = (int) Math.floor(s + 1e-6);
			this.e = at.edge;
			this.port = at.v <= w - at.v;
			double ee = Math.min(at.u, at.length - at.u);
			this.cut = port && sd < 2 && ee >= 2 && iu >= CUT0 && iu <= CUT1;
		}

		double inset(int h) {
			return h < 8 ? (8 - h) * 0.9 : 0;
		}

		void put(int h, BlockState state) {
			if (h < 8 && e < inset(h)) {
				return;
			}
			c.set(y0 + h, state);
		}

		void fill(int from, int to, BlockState state) {
			for (int h = from; h <= to; h++) {
				put(h, state);
			}
		}
	}

	private static void hull(Column c, At at, Mat m) {
		Cell k = new Cell(c, at, m);
		for (int h = 1; h <= 3; h++) {
			k.put(h, m.black);
		}
		if (k.e < 2 && !k.cut) {
			skin(k);
		} else {
			k.fill(4, WATER, m.air);
			for (int d = 0; d < 10; d++) {
				deck(k, d);
			}
		}
		sunDeck(k);
		funnels(k);
		plumes(k);
	}

	private static void skin(Cell k) {
		Mat m = k.m;
		for (int h = 4; h <= SUN - 1; h++) {
			if (k.e < k.inset(h)) {
				continue;
			}
			int d = (h - 4) / 12, rel = (h - 4) % 12;
			BlockState b = h <= 13 ? m.red : h <= 51 ? m.black : m.white;
			if (h >= 16 && d < 9 && (rel == 5 || rel == 6) && (k.iu + k.ia + 600) % 6 < 2) {
				b = k.e < 1 ? m.glass : m.lamp;
			} else if (d == 9 && rel >= 2 && rel <= 9) {
				b = m.pane;
			}
			k.put(h, b);
		}
		k.put(SUN, m.white);
	}

	// decks

	private static void deck(Cell k, int d) {
		Mat m = k.m;
		int f = FLOOR[d];
		Room r = room(d, k.iu);
		if (k.cut) {
			edge(k, d, f, r);
			return;
		}
		boolean hole = hole(d, k.iu, k.ia);
		if ((r != Room.VOID || gallery(d, k.iu)) && !hole) {
			k.put(f, floorOf(k, r));
		}
		if (hole || wellAt(k.iu, k.ia) != null) {
			holes(k, d, f);
			return;
		}
		switch (r) {
			case CABIN -> cabin(k, d, f);
			case STEER, STORES, HOLD -> stores(k, f, r);
			case BOILER -> boiler(k, f);
			case ENGINE -> engine(k, f);
			case VOID -> {
				chandelier(k, d, f);
				if (galleryRail(d, k.iu)) {
					k.put(f + 1, m.fence);
				}
			}
			case BATH -> bath(k, f);
			case EMBARK -> embark(k, f);
			case GYM -> gym(k, f);
			case GALLEY -> galley(k, f);
			case POST -> post(k, f);
			case SALOON -> saloon(k, f);
			case BALLROOM -> ballroom(k, f);
			case STAIRS -> stairs(k, d, f);
			case LIBRARY -> library(k, f);
			case PROM -> prom(k, f);
			case CREW -> crew(k, f);
		}
		bulkhead(k, d, f, r);
		holes(k, d, f);
		if (r != Room.VOID && r != Room.CABIN && !hole && k.iu % 8 == 4 && (k.ia + 64) % 8 == 4 && ceilingSolid(d, k.iu, k.ia) && k.sd >= 2) {
			k.put(f + 11, m.hang);
		}
	}

	private static boolean ceilingSolid(int d, int iu, int ia) {
		if (d >= 9) {
			return !hole(10, iu, ia);
		}
		return hasFloor(d + 1, iu) && !hole(d + 1, iu, ia);
	}

	private static BlockState floorOf(Cell k, Room r) {
		Mat m = k.m;
		return switch (r) {
			case STEER, BOILER, ENGINE, HOLD, STORES -> m.andesite;
			case BATH -> inPool(k) ? m.water : (k.iu + k.ia) % 2 == 0 ? m.tileA : m.tileB;
			case EMBARK -> m.quartz;
			case GALLEY -> m.stone;
			case SALOON -> m.dark;
			case BALLROOM -> Math.floorMod(Math.floorDiv(k.iu, 2) + Math.floorDiv(k.ia, 2), 2) == 0 ? m.birch : m.dark;
			case STAIRS -> Math.floorMod(Math.floorDiv(k.iu, 3) + Math.floorDiv(k.ia, 3), 2) == 0 ? m.quartz : m.black;
			case CABIN, GYM, LIBRARY, PROM -> m.plank;
			case VOID -> m.dark;
			default -> m.oak;
		};
	}

	/** The open port side: floors run out to the edge, rooms show behind a pane or a rail, and the bottom is glass. */
	private static void edge(Cell k, int d, int f, Room r) {
		Mat m = k.m;
		if (d == 0) {
			k.put(f, m.black);
			k.fill(f + 1, f + 11, m.glass);
			return;
		}
		if (r == Room.VOID && !gallery(d, k.iu)) {
			return;
		}
		k.put(f, m.plank);
		if (k.sd != 1 || hole(d, k.iu, k.ia)) {
			return;
		}
		if (r == Room.CABIN) {
			k.fill(f + 1, f + 11, m.pane);
		} else if (!(d == 1 && Math.abs(k.iu - GANGWAY) <= 4)) {
			k.put(f + 1, m.fence);
		}
	}

	// cabins

	private static int zoneStart(int iu) {
		return ZONE[zoneOf(iu)];
	}

	private static void cabin(Cell k, int d, int f) {
		Mat m = k.m;
		int sd = k.sd, iu = k.iu, start = zoneStart(iu), n = (iu - start) / 12, a = (iu - start) % 12;
		boolean cross = cross(iu), post = d == 3 && start == 90 && n == 2 && k.port;
		if (sd >= 39 || (cross && sd >= 26)) {
			k.put(f + 1, (iu / 6 + k.ia / 6) % 2 == 0 ? m.carpetBlue : m.carpetRed);
			if (sd >= 39 && (iu + 3) % 6 == 0 && (k.ia + 60) % 6 == 0) {
				k.put(f + 1, m.fern);
			}
			if (sd >= 39 && (iu + 3) % 12 == 6 && (k.ia + 60) % 12 == 3) {
				k.put(f + 1, m.sfence);
				k.put(f + 2, m.plate);
			}
			if (iu % 8 == 4 && (k.ia + 64) % 8 == 4) {
				k.put(f + 11, m.hang);
			}
			return;
		}
		if (sd < 2) {
			return;
		}
		if (sd >= 20 && sd <= 24) {
			k.put(f + 1, m.carpetRed);
			if (iu % 8 == 4 && sd == 22) {
				k.put(f + 11, m.hang);
			}
			return;
		}
		boolean inner = sd >= 26;
		if (inner && (sd == 38 || (k.w < 80 && k.ac < 1))) {
			k.fill(f + 1, f + 11, m.birch);
			return;
		}
		if (sd == 19 || sd == 25) {
			if (a == 6) {
				k.put(f + 1, post ? m.doorOak : m.doorIron);
				k.put(f + 2, post ? m.doorOakTop : m.doorIronTop);
				k.fill(f + 3, f + 11, m.birch);
			} else {
				k.fill(f + 1, f + 11, m.birch);
			}
			return;
		}
		if (a == 0) {
			k.fill(f + 1, f + 11, m.birch);
			return;
		}
		int back = inner ? 37 : 18, foot = inner ? 36 : 17;
		String colour = d <= 2 ? "light_gray" : d <= 4 ? "blue" : "red";
		if (a == 2 && (sd == back || sd == foot)) {
			k.put(f + 1, Blk.of(colour + "_bed[facing=" + toward(k.port) + ",part=" + (sd == back ? "head" : "foot") + "]"));
		} else if (a == 2 && sd == foot - 1) {
			k.put(f + 1, m.barrel);
		} else if (a == 9 && sd == (inner ? 27 : back)) {
			k.put(f + 1, m.chart);
		} else if (a == 11 && sd == back) {
			k.put(f + 1, m.cauldron);
		} else if (a >= 3 && a <= 8 && sd >= (inner ? 29 : 6) && sd <= (inner ? 33 : 11)) {
			k.put(f + 1, m.carpetBlue);
		}
		if (a == 6 && sd == (inner ? 31 : 10)) {
			k.put(f + 11, m.hang);
		}
	}

	// halls

	private static void stores(Cell k, int f, Room r) {
		Mat m = k.m;
		int lu = Math.floorMod(k.iu, 6), lv = Math.floorMod(k.ia + 60, 6);
		if (lu >= 1 && lu <= 3 && lv >= 1 && lv <= 3 && k.sd >= 3) {
			int stack = 1 + hash(k.iu / 6, (k.ia + 60) / 6, r.ordinal()) % 3;
			k.fill(f + 1, f + stack, r == Room.STORES ? m.barrel : r == Room.HOLD ? m.crate : m.iron);
		}
	}

	private static void boiler(Cell k, int f) {
		Mat m = k.m;
		int bu = Math.floorMod(k.iu - 90, 20), bv = Math.floorMod(k.ia + 50, 20);
		if (bu >= 2 && bu <= 11 && bv >= 2 && bv <= 11 && k.sd >= 4) {
			k.fill(f + 1, f + 7, m.iron);
			k.put(f + 8, m.copper);
			if (bu == 2 && bv >= 5 && bv <= 8) {
				k.fill(f + 1, f + 2, m.furnace);
			}
		}
		if (bu == 16 && bv == 16) {
			k.put(f + 1, m.lantern);
		}
	}

	private static void engine(Cell k, int f) {
		Mat m = k.m;
		for (int fu : FUNNEL) {
			int du = Math.abs(k.iu - fu);
			if (du <= 5 && k.sd >= 16 && k.sd <= 28) {
				k.fill(f + 1, f + 3, m.iron);
				if (du <= 2 && k.sd >= 19 && k.sd <= 25) {
					k.fill(f + 4, f + 24, m.copper);
					k.put(f + 25, m.cut);
					if (k.sd == 19 || k.sd == 25) {
						k.put(f + 12, m.shroom);
					}
				}
				if ((k.sd == 16 || k.sd == 28) && du <= 3) {
					k.put(f + 2, m.shroom);
				}
			}
		}
		if (k.iu >= 274 && k.iu <= 536 && k.ia == 0) {
			k.fill(f + 4, f + 5, m.copper);
			if (k.iu % 6 == 0) {
				k.fill(f + 1, f + 3, m.bars);
			}
		}
		if (k.iu >= 280 && k.iu <= 530 && k.sd >= 7 && k.sd <= 9 && k.iu % 8 >= 2 && k.iu % 8 <= 4) {
			k.fill(f + 1, f + 2, m.iron);
			k.put(f + 3, m.rod);
		}
		if (k.iu % 12 == 6 && (k.ia + 60) % 12 == 6) {
			k.put(f + 1, m.lantern);
		}
	}

	/** The room over an engine hall or a saloon is a void to the next floor: lamps on chains. */
	private static void chandelier(Cell k, int d, int f) {
		Mat m = k.m;
		int up = d + 1;
		while (up < 10 && room(up, k.iu) == Room.VOID) {
			up++;
		}
		if (d == up - 1 && k.iu % 12 == 6 && (k.ia + 60) % 12 == 6 && !hole(up, k.iu, k.ia)) {
			k.fill(f + 8, f + 11, m.chain);
			k.put(f + 7, m.hang);
		}
	}

	static boolean inPool(Cell k) {
		return k.iu >= 612 && k.iu <= 676 && k.ac <= 19 && wellAt(k.iu, k.ia) == null;
	}

	private static void bath(Cell k, int f) {
		Mat m = k.m;
		boolean pool = inPool(k);
		if (pool) {
			k.put(2, m.tileB);
			k.put(3, m.water);
		}
		if (k.iu >= 603 && k.iu <= 605 && k.ia >= -16 && k.ia <= -14) {
			k.put(4, m.air);
			k.put(3, m.sand);
			return;
		}
		if (pool || wellAt(k.iu, k.ia) != null) {
			return;
		}
		if (k.iu % 16 == 8 && (k.ia + 64) % 16 == 8) {
			k.fill(f + 1, f + 11, m.pillar);
		} else if (k.iu >= 614 && k.iu <= 674 && k.ac >= 21 && k.ac <= 22 && k.iu % 4 < 2) {
			k.put(f + 1, k.ia < 0 ? m.longChairS : m.longChairN);
		} else if (k.iu >= 614 && k.iu <= 674 && k.ac >= 24 && k.ac <= 24 && k.iu % 8 == 3) {
			k.put(f + 1, m.sfence);
			k.put(f + 2, m.plate);
		} else if (k.sd >= 3 && k.sd <= 4 && k.iu >= 548 && k.iu <= 672 && k.iu % 4 != 0) {
			k.fill(f + 1, f + 2, m.barrel);
		} else if (k.iu >= 606 && k.iu <= 611 && k.ac <= 3) {
			k.fill(f + 1, f + 1 + (k.iu - 605), m.quartz);
		} else if (k.iu >= 548 && k.iu <= 672 && k.iu % 12 == 6 && (k.ia + 64) % 12 == 3 && k.ac > 5) {
			k.put(f + 1, m.fern);
		}
	}

	private static void embark(Cell k, int f) {
		Mat m = k.m;
		if (k.ac <= 3) {
			k.put(f + 1, m.carpetRed);
		}
		if (k.iu >= 552 && k.iu <= 572 && k.ia == 6) {
			k.fill(f + 1, f + 2, m.quartz);
		}
		if (k.iu >= 552 && k.iu <= 572 && k.ia == 10) {
			k.fill(f + 1, f + 4, m.shelf);
		}
		if (Math.abs(k.iu - 560) <= 2 && Math.abs(k.ia + 10) <= 2) {
			return;
		}
		if (k.sd >= 3 && k.iu % 8 == 3 && (k.ia + 64) % 10 == 2 && k.ac > 4) {
			k.fill(f + 1, f + 1 + hash(k.iu, k.ia, 3) % 3, m.barrel);
		}
		// Benches back to back in pairs, a palm in a tub at every corner of the hall and a trolley of luggage at the gangway.
		int bu = Math.floorMod(k.iu - 540, 14), bv = Math.floorMod(k.ia + 64, 12);
		if (k.sd >= 4 && k.ac > 5 && k.iu >= 576 && k.iu <= 676 && bu >= 3 && bu <= 8 && (bv == 4 || bv == 5) && hash(k.iu / 14, (k.ia + 64) / 12, 5) % 3 != 0) {
			k.put(f + 1, bv == 4 ? m.chairN : m.chairS);
		}
		if (k.iu % 20 == 10 && (k.ia + 64) % 20 == 10 && k.sd >= 5 && k.ac > 5) {
			k.put(f + 1, m.cauldron);
			k.fill(f + 2, f + 3, m.leaves);
			k.put(f + 1 + 3, m.leaves);
		}
		if (Math.abs(k.iu - Liner.GANGWAY) <= 6 && k.sd >= 5 && k.sd <= 9 && (k.iu + k.sd) % 3 != 0) {
			k.fill(f + 1, f + 1 + hash(k.iu, k.sd, 8) % 2, m.hay);
		}
	}

	private static void gym(Cell k, int f) {
		Mat m = k.m;
		int lu = Math.floorMod(k.iu, 8), lv = Math.floorMod(k.ia + 64, 8);
		if (k.sd >= 3) {
			if (lu == 3 && lv == 3) {
				k.fill(f + 1, f + 2, m.iron);
			} else if (lu == 5 && lv == 3) {
				k.fill(f + 1, f + 3, m.fence);
				k.put(f + 4, m.bars);
			} else if (lu >= 2 && lu <= 5 && lv == 6) {
				k.put(f + 1, m.hay);
			}
		}
	}

	private static void galley(Cell k, int f) {
		Mat m = k.m;
		int lu = Math.floorMod(k.iu - 270, 8), lv = Math.floorMod(k.ia + 64, 8);
		if (k.sd >= 3 && lu >= 2 && lu <= 5) {
			if (lv == 2) {
				k.put(f + 1, lu % 2 == 0 ? m.blast : m.smoker);
				k.put(f + 2, m.stone);
			} else if (lv == 3) {
				k.put(f + 1, m.stone);
			} else if (lv == 6 && lu == 3) {
				k.put(f + 1, m.cauldron);
			}
		}
	}

	private static void post(Cell k, int f) {
		Mat m = k.m;
		if (k.sd >= 3 && k.sd <= 5 && k.iu % 3 != 0) {
			k.fill(f + 1, f + 3, m.shelf);
		} else if (k.sd >= 12 && k.iu % 10 == 5 && (k.ia + 64) % 10 == 5) {
			k.fill(f + 1, f + 2, m.brown);
		} else if (k.iu >= 556 && k.iu <= 664 && k.ac >= 12 && k.ac <= 13) {
			// Two long sorting counters, a letter box in every other bay.
			k.put(f + 1, m.stone);
			if (k.iu % 2 == 0) {
				k.put(f + 2, m.shelfLow);
			}
		} else if (k.iu >= 556 && k.iu <= 664 && k.ac >= 26 && k.ac <= 27 && k.iu % 6 < 4) {
			k.fill(f + 1, f + 3, m.shelf);
		} else if (k.iu % 12 == 6 && (k.ia + 64) % 12 == 6 && k.ac > 5) {
			k.put(f + 1, m.lectern);
		} else if (k.iu % 9 == 4 && (k.ia + 64) % 9 == 4 && k.ac > 5) {
			k.fill(f + 1, f + 2, m.barrel);
		}
	}

	/** The saloon's tables: a lattice of five, every other cell laid for four. */
	static boolean tableCell(int iu, int ia) {
		int cu = Math.floorDiv(iu - 270, 5), cv = Math.floorDiv(ia + 50, 5);
		return Math.floorMod(cu + cv, 2) == 0;
	}

	public static boolean tableAt(int iu, int ia) {
		return iu >= 272 && iu < 538 && Math.floorMod(iu - 270, 5) == 2 && Math.floorMod(ia + 50, 5) == 2 && tableCell(iu, ia) && Math.abs(ia) < 47;
	}

	private static void saloon(Cell k, int f) {
		Mat m = k.m;
		if (k.sd < 3 || k.sd > 46 || !tableCell(k.iu, k.ia)) {
			return;
		}
		int lu = Math.floorMod(k.iu - 270, 5), lv = Math.floorMod(k.ia + 50, 5);
		if (lu == 2 && lv == 2) {
			k.put(f + 1, m.sfence);
			k.put(f + 2, Math.floorMod(Math.floorDiv(k.iu - 270, 5), 2) == 0 ? m.lantern : m.plate);
		} else if (lu == 1 && lv == 2) {
			k.put(f + 1, m.chairW);
		} else if (lu == 3 && lv == 2) {
			k.put(f + 1, m.chairE);
		} else if (lu == 2 && lv == 1) {
			k.put(f + 1, m.chairN);
		} else if (lu == 2 && lv == 3) {
			k.put(f + 1, m.chairS);
		}
	}

	private static void ballroom(Cell k, int f) {
		Mat m = k.m;
		if (k.iu >= 272 && k.iu <= 284 && k.ac <= 14) {
			k.put(f + 1, m.plank);
			if (k.iu == 276 && k.ac <= 2) {
				k.put(f + 2, m.jukebox);
			}
			return;
		}
		if (k.sd >= 3 && (k.iu - 270) % 16 == 8 && (k.ia + 64) % 16 == 8) {
			k.put(f + 1, m.fern);
		}
		if (k.sd >= 3 && (k.iu - 270) % 12 == 0 && (k.ia + 64) % 12 == 0) {
			k.fill(f + 1, f + 3, m.fence);
			k.put(f + 4, m.lantern);
		}
		// Gilt chairs round the walls for those who are not dancing.
		if (k.sd >= 3 && k.sd <= 4 && (k.iu - 270) % 4 == 1 && k.iu > 284) {
			k.put(f + 1, k.port ? m.chairS : m.chairN);
		}
	}

	private static void stairs(Cell k, int d, int f) {
		Mat m = k.m;
		if (k.ac <= 3 && k.iu < GRAND.u0()) {
			k.put(f + 1, m.carpetRed);
		}
		if (k.sd >= 4 && (k.iu == 560 || k.iu == 620 || k.iu == 660) && (k.ia == -30 || k.ia == 30)) {
			k.fill(f + 1, f + 11, m.pillar);
		}
		if (k.sd >= 4 && k.iu % 12 == 6 && (k.ia + 60) % 14 == 6 && wellAt(k.iu, k.ia) == null && !opening(d + 1, k.iu, k.ia)) {
			k.put(f + 1, m.fern);
		}
		if (wellAt(k.iu, k.ia) != null || opening(d, k.iu, k.ia) || opening(d + 1, k.iu, k.ia)) {
			return;
		}
		// Panelled walls of books along both sides, with a sofa and a table set in front of them.
		if (k.sd >= 3 && k.sd <= 4 && (k.iu - 540) % 10 < 7 && Math.abs(k.iu - 585) > 14) {
			k.fill(f + 1, f + 3, m.shelf);
		}
		int su = Math.floorMod(k.iu - 541, 16), sv = Math.floorMod(k.ia + 64, 16);
		if (k.sd >= 6 && k.ac > 12 && su <= 7 && sv <= 4) {
			if (su == 3 && sv == 2) {
				k.put(f + 1, m.sfence);
				k.put(f + 2, m.plate);
			} else if (su >= 2 && su <= 4 && sv == 0) {
				k.put(f + 1, m.chairS);
			} else if (su >= 2 && su <= 4 && sv == 4) {
				k.put(f + 1, m.chairN);
			}
		}
	}

	private static void library(Cell k, int f) {
		Mat m = k.m;
		int lu = Math.floorMod(k.iu - 270, 12), lv = Math.floorMod(k.ia + 64, 8);
		if (k.sd >= 3) {
			if (lv == 4 && lu >= 2 && lu <= 10) {
				k.fill(f + 1, f + 4, m.shelf);
			} else if (lv == 1 && lu == 6) {
				k.put(f + 1, m.lectern);
			} else if (lv == 2 || lv == 3) {
				k.put(f + 1, m.carpetGreen);
			}
		}
	}

	private static void prom(Cell k, int f) {
		Mat m = k.m;
		if (k.iu >= 270 && k.iu < 540) {
			for (int du = -2; du <= 2; du++) {
				for (int dv = -2; dv <= 2; dv++) {
					if (Math.floorMod(k.iu + du - 270, 14) == 7 && Math.floorMod(k.ia + dv + 63, 14) == 7 && k.sd >= 4 && Math.abs(du) + Math.abs(dv) <= 3) {
						if (du == 0 && dv == 0) {
							k.fill(f + 1, f + 6, m.jungle);
						} else {
							k.fill(f + 6, f + 8, m.leaves);
						}
					}
				}
			}
			int pu = Math.floorMod(k.iu - 270, 14), pv = Math.floorMod(k.ia + 63, 14);
			// A bench round every palm, and a table with four chairs between them.
			if (k.sd >= 4 && (Math.max(Math.abs(pu - 7), Math.abs(pv - 7)) == 2 && (pu == 5 || pu == 9 || pv == 5 || pv == 9))) {
				k.put(f + 1, pu == 5 ? m.chairW : pu == 9 ? m.chairE : pv == 5 ? m.chairN : m.chairS);
			}
			if (k.sd >= 4 && pu == 0 && pv == 0) {
				k.put(f + 1, m.sfence);
				k.put(f + 2, m.plate);
			} else if (k.sd >= 4 && (Math.abs(pu - 14) == 1 || pu == 1) && pv == 0) {
				k.put(f + 1, pu == 1 ? m.chairE : m.chairW);
			} else if (k.sd >= 4 && pu == 0 && (pv == 1 || pv == 13)) {
				k.put(f + 1, pv == 1 ? m.chairS : m.chairN);
			}
			return;
		}
		if (k.sd >= 5 && k.sd <= 7 && k.iu % 7 == 3 && !hole(9, k.iu, k.ia)) {
			k.put(f + 1, m.deckChair);
		}
		// Open decks, laid out in blocks of eight: a table with chairs, a row of long chairs, a planter, or a clear walk.
		int cu = Math.floorDiv(k.iu, 8), cv = Math.floorDiv(k.ia + 64, 8), lu = Math.floorMod(k.iu, 8), lv = Math.floorMod(k.ia + 64, 8);
		if (k.sd < 9 || k.ac < 3 || hole(9, k.iu, k.ia) || wellAt(k.iu, k.ia) != null || opening(10, k.iu, k.ia)) {
			return;
		}
		switch (hash(cu, cv, 17) % 5) {
			case 0, 1 -> {
				if (lu == 4 && lv == 4) {
					k.put(f + 1, m.sfence);
					k.put(f + 2, m.plate);
				} else if (lu == 3 && lv == 4) {
					k.put(f + 1, m.chairW);
				} else if (lu == 5 && lv == 4) {
					k.put(f + 1, m.chairE);
				} else if (lu == 4 && (lv == 3 || lv == 5)) {
					k.put(f + 1, lv == 3 ? m.chairN : m.chairS);
				}
			}
			case 2 -> {
				if (lu >= 2 && lu <= 6 && lv == 3 && lu % 2 == 0) {
					k.put(f + 1, m.deckChair);
				}
			}
			case 3 -> {
				if (lu >= 3 && lu <= 5 && lv >= 3 && lv <= 5) {
					k.put(f + 1, m.cauldron);
					k.put(f + 2, lu == 4 && lv == 4 ? m.jungle : m.leaves);
				}
			}
			default -> {
			}
		}
	}

	private static void crew(Cell k, int f) {
		int lu = Math.floorMod(k.iu - 830, 6), lv = Math.floorMod(k.ia + 64, 4);
		if (k.sd >= 3 && lv == 1 && (lu == 1 || lu == 2)) {
			k.put(f + 1, Blk.of("white_bed[facing=east,part=" + (lu == 1 ? "foot" : "head") + "]"));
		}
	}

	// walls between rooms, rails round holes, the wells

	private static void bulkhead(Cell k, int d, int f, Room r) {
		Mat m = k.m;
		boolean boundary = false;
		for (int i = 1; i < 6; i++) {
			boundary |= k.iu == ZONE[i];
		}
		if (!boundary || room(d, k.iu - 1) == r || k.sd < 2) {
			return;
		}
		boolean cabins = r == Room.CABIN || room(d, k.iu - 1) == Room.CABIN;
		boolean open = k.ac <= 5 || (cabins ? k.sd >= 20 && k.sd <= 24 : k.sd >= 3 && k.sd <= 9);
		if (!open) {
			k.fill(f + 1, f + 11, m.birch);
		}
	}

	private static void holes(Cell k, int d, int f) {
		Mat m = k.m;
		Well w = wellAt(k.iu, k.ia);
		if (w != null) {
			flights(k, f, w);
			return;
		}
		if (d == 0 || hole(d, k.iu, k.ia) || !hasFloor(d, k.iu)) {
			return;
		}
		boolean near = false;
		for (int[] n : new int[][] {{1, 0}, {-1, 0}, {0, 1}, {0, -1}}) {
			near |= hole(d, k.iu + n[0], k.ia + n[1]);
		}
		if (near && !entry(k.iu, k.ia)) {
			k.put(f + 1, m.fence);
		}
	}

	private static boolean entry(int iu, int ia) {
		for (Well w : WELLS) {
			int b = ia + w.width() / 2;
			if (iu == w.u0() - 1 && (b >= 0 && b < w.lane() || b >= w.width() - w.lane() && b < w.width())) {
				return true;
			}
		}
		return false;
	}

	/** Flights for one deck: up the left lane east, over a landing and back up the right lane west to the next floor. */
	private static void flights(Cell k, int f, Well w) {
		Mat m = k.m;
		int a = k.iu - w.u0(), b = k.ia + w.width() / 2;
		if (b < w.lane() && a < 6) {
			k.put(f + 1 + a, m.stepE);
		}
		if (a >= 6) {
			k.put(f + 6, m.plank);
		}
		if (b >= w.width() - w.lane() && a < 6) {
			k.put(f + 12 - a, m.stepW);
		}
	}

	// sun deck and what stands on it

	private static void sunDeck(Cell k) {
		Mat m = k.m;
		boolean hole = hole(10, k.iu, k.ia);
		if (!hole) {
			k.put(SUN, m.plank);
		}
		if (k.e < 2 && !hole) {
			k.fill(SUN + 1, SUN + 2, m.bars);
		}
		if (k.sd >= 2 && !hole) {
			sunFeatures(k);
		}
		if (hole) {
			return;
		}
		boolean near = false;
		for (int[] n : new int[][] {{1, 0}, {-1, 0}, {0, 1}, {0, -1}}) {
			near |= hole(10, k.iu + n[0], k.ia + n[1]);
		}
		if (near && !entry(k.iu, k.ia)) {
			k.put(SUN + 1, m.fence);
		}
		dome(k);
	}

	private static void sunFeatures(Cell k) {
		Mat m = k.m;
		if (k.sd == 3 && k.iu % 20 == 10 && k.iu > 30 && k.iu < 870) {
			k.fill(SUN + 1, SUN + 3, m.fence);
			k.put(SUN + 4, m.lantern);
		}
		if (k.sd >= 6 && k.sd <= 8 && k.iu % 9 == 4 && (k.iu < 270 || k.iu > 540) && k.iu > 40 && k.iu < 690) {
			k.put(SUN + 1, m.deckChair);
		}
		// The bridge: a deckhouse with a door in its back wall, windows all round, a wheel and a chart table.
		if (k.iu >= 700 && k.iu <= 742 && k.ac <= 22) {
			boolean wall = k.iu == 700 || k.iu == 742 || Math.round(k.ac) == 22;
			if (wall) {
				boolean door = k.iu == 700 && k.ac <= 1;
				for (int h = SUN + 1; h <= SUN + 7; h++) {
					if (door && h <= SUN + 2) {
						continue;
					}
					k.put(h, h >= SUN + 3 && h <= SUN + 5 ? m.pane : m.white);
				}
			}
			k.put(SUN + 8, m.quartz);
			if (k.iu == 736 && k.ia == 0) {
				k.put(SUN + 1, m.lectern);
			} else if (k.iu == 730 && k.ia == 10) {
				k.put(SUN + 1, m.chart);
			} else if (k.iu == 720 && k.ia == 0) {
				k.put(SUN + 7, m.hang);
			}
		}
		// Two masts with a yard each and a lantern at the head.
		for (int mu : new int[] {800, 180}) {
			int top = mu == 800 ? 172 : 158;
			if (k.iu == mu && k.ia == 0) {
				k.fill(SUN + 1, top, m.mast);
				k.put(top + 1, m.lantern);
			}
			if (k.iu == mu && k.ac <= 11 && k.ac > 0) {
				k.put(mu == 800 ? 165 : 150, m.yard);
			}
		}
	}

	private static void dome(Cell k) {
		Mat m = k.m;
		double du = (k.iu + 0.5 - (DOME_U + 0.5)) / 13.0, dv = k.ia / 12.0;
		if (du * du + dv * dv > 1.2) {
			return;
		}
		for (int h = SUN + 1; h <= SUN + 15; h++) {
			double t = du * du + dv * dv + Math.pow((h - SUN - 1) / 15.0, 2);
			if (t <= 1.0 && t > 0.78) {
				k.put(h, h == SUN + 1 ? m.quartz : m.glass);
			}
		}
	}

	/**
	 * Four funnels, hollow, each with a ladder up the inside of its fore wall from the engine room to the rim, a floor at every deck
	 * that has one and a doorway into it on the fore side of each of those floors.
	 */
	private static void funnels(Cell k) {
		Mat m = k.m;
		for (int fu : FUNNEL) {
			double dx = (k.iu - fu) / 10.5, dz = k.ia / 14.5, r2 = dx * dx + dz * dz;
			if (r2 > 1) {
				continue;
			}
			boolean wall = r2 > 0.5, shaft = k.iu == fu - 7 && k.ia == 0;
			for (int h = 5; h < SUN; h++) {
				BlockState b = m.air;
				if (wall) {
					b = h % 12 == 6 ? m.gold : m.dark;
					int deck = (h - 4) / 12, rel = (h - 4) % 12;
					if (k.iu > fu && k.ia >= -1 && k.ia <= 0 && rel >= 1 && rel <= 3 && hasFloor(deck, k.iu)) {
						b = m.air;
					}
				} else if ((h - 4) % 12 == 0 && !shaft && hasFloor((h - 4) / 12, k.iu)) {
					b = m.plank;
				} else if (shaft) {
					b = m.ladder;
				}
				k.put(h, b);
			}
			if (wall) {
				for (int h = SUN; h <= FUNNEL_TOP; h++) {
					BlockState b = h > 180 ? m.black : h == 165 ? m.white : m.red;
					if (r2 > 0.7 && (h == 140 || h == 152)) {
						b = m.shroom;
					}
					if (h >= 188 && r2 < 0.55) {
						b = m.air;
					}
					if (k.iu > fu && k.ia >= -1 && k.ia <= 0 && h >= SUN + 1 && h <= SUN + 3) {
						b = m.air;
					}
					if (shaft) {
						b = m.air;
					}
					k.put(h, b);
				}
				if (k.iu == fu - 8 && k.ia == 0) {
					for (int h = SUN + 6; h < FUNNEL_TOP - 4; h += 12) {
						k.put(h, m.lamp);
					}
				}
			} else {
				k.put(SUN, shaft ? m.ladder : m.plank);
				for (int h = SUN + 1; h < FUNNEL_TOP - 3; h++) {
					k.put(h, shaft ? m.ladder : m.air);
				}
				if (shaft) {
					k.put(FUNNEL_TOP - 3, m.ladder);
					k.put(FUNNEL_TOP - 2, m.ladder);
				}
			}
		}
	}

	/** The smoke as the painter drew it: round lobes that stream aft from every funnel and keep their shape in any wind. */
	private static void plumes(Cell k) {
		Mat m = k.m;
		for (int i = 0; i < FUNNEL.length; i++) {
			int du = FUNNEL[i] - k.iu;
			if (du < 0 || du > 110 || k.ac > 40) {
				continue;
			}
			double centre = FUNNEL_TOP + 4 + 0.14 * du + 2.2 * Math.sin(du / 11.0), off = 3 * Math.sin(du / 16.0 + i);
			double r = 3.5 + du * 0.075 + 1.2 * Math.cos(du / 7.0), lateral = (k.ia - off) * (k.ia - off);
			if (lateral > r * r) {
				continue;
			}
			double half = Math.sqrt(r * r - lateral);
			for (int h = (int) Math.ceil(centre - half); h <= (int) Math.floor(centre + half); h++) {
				k.put(h, (du / 9 + h / 5) % 3 == 0 ? m.smokeB : m.smokeA);
			}
		}
	}

	// the landing stage

	/** The landing stage: a deck level with the first deck's floor, on posts, with a rail and a lantern on every other post along each side. */
	private static void pontoon(Column c, At at, Mat m) {
		int y0 = at.base, iv = (int) Math.floor(at.v), iu = (int) Math.floor(at.u);
		boolean post = (iv == 0 || iv == 11) && iu % 8 == 0;
		if (post) {
			c.fill(y0 + 1, y0 + WATER, m.fence);
		}
		c.set(y0 + FLOOR[1], iv == 0 || iv == 11 ? m.dark : m.plank);
		if (post) {
			c.set(y0 + FLOOR[1] + 1, m.fence);
			c.set(y0 + FLOOR[1] + 2, m.lantern);
		} else if (iv == 0 || iv == 11) {
			c.set(y0 + FLOOR[1] + 1, m.fence);
		}
	}

	/**
	 * The isle at the far end of the pier: sand shelving up from the sea bed, a level top of grass crossed by a boardwalk from the pier
	 * to the middle, palms in tubs of sand, lamp posts down the walk and luggage piled by the pier where the passengers came ashore.
	 */
	private static void isle(Column c, At at, Mat m) {
		int y0 = at.base, h = isleHeight(at.edge);
		if (h < 1) {
			return;
		}
		c.fill(y0 + 1, y0 + h - 1, m.sandBlock);
		boolean top = h >= ISLE_TOP;
		int ix = (int) Math.floor(at.lx), iz = (int) Math.floor(at.lz);
		boolean walk = top && Math.abs(ix) <= 2 && iz >= 0 && iz <= ISLE_R;
		boolean ring = top && Math.abs(Math.hypot(at.lx, at.lz) - 16) < 1.5;
		c.set(y0 + h, walk || ring ? m.plank : top ? m.grass : m.sandBlock);
		if (!top) {
			return;
		}
		if (walk && (iz + 64) % 8 == 0 && Math.abs(ix) == 2) {
			c.fill(y0 + h + 1, y0 + h + 2, m.fence);
			c.set(y0 + h + 3, m.lantern);
		}
		if (!walk && !ring && at.edge > 4) {
			for (int du = -2; du <= 2; du++) {
				for (int dv = -2; dv <= 2; dv++) {
					int px = ix + du, pz = iz + dv;
					if (Math.floorMod(px, 11) == 5 && Math.floorMod(pz, 13) == 6 && hash(px / 11, pz / 13, 2) % 3 != 0 && Math.abs(px) > 3 && Math.hypot(px, pz) > 8) {
						int tall = 5 + hash(px, pz, 4) % 4;
						if (du == 0 && dv == 0) {
							c.fill(y0 + h + 1, y0 + h + tall, m.jungle);
						} else if (Math.abs(du) + Math.abs(dv) <= 3) {
							c.fill(y0 + h + tall - 1, y0 + h + tall, m.leaves);
						}
					}
				}
			}
			if (Math.floorMod(ix, 9) == 4 && Math.floorMod(iz, 9) == 4 && at.edge > 6) {
				c.set(y0 + h + 1, hash(ix, iz, 6) % 2 == 0 ? m.deckChair : m.barrel);
			}
		}
		if (at.edge > 3 && iz > ISLE_R - 22 && Math.abs(ix) >= 4 && Math.abs(ix) <= 8 && Math.floorMod(ix + iz, 2) == 0) {
			c.fill(y0 + h + 1, y0 + h + 1 + hash(ix, iz, 7) % 3, m.crate);
		}
	}

	// for the kind

	/** The table spots in the saloon within a range of a block, as world positions. */
	public static List<BlockPos> plates(SetPiece piece, double px, double pz, double range) {
		int x0 = piece.x - LENGTH / 2;
		List<BlockPos> out = new ArrayList<>();
		for (int iu = Math.max(272, (int) (px - range - x0)); iu < Math.min(538, (int) (px + range - x0)); iu++) {
			for (int ia = -47; ia <= 47; ia++) {
				if (tableAt(iu, ia) && Math.abs(piece.z + ia - pz) <= range) {
					out.add(new BlockPos(x0 + iu, piece.base + FLOOR[4] + 2, piece.z + ia));
				}
			}
		}
		return out;
	}

	/** Which deck a height is on, 0 to 9, or 10 for the sun deck and above, or -1 below the lowest. */
	public static int deckAt(SetPiece piece, double y) {
		double h = y - piece.base;
		if (h < FLOOR[0]) {
			return -1;
		}
		return h >= SUN ? 10 : (int) ((h - FLOOR[0]) / 12);
	}

	/** Whether a world column is over the hull. */
	public static boolean over(SetPiece piece, double x, double z) {
		return Math.abs(x - piece.x) <= LENGTH / 2.0 && Math.abs(z - piece.z) <= BEAM / 2.0;
	}
}
