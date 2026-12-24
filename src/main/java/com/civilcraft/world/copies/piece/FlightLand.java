package com.civilcraft.world.copies.piece;

import com.civilcraft.world.copies.Rigging;
import com.civilcraft.world.copies.land.Column;
import com.civilcraft.world.copies.land.Dresser;
import com.civilcraft.world.copies.land.Land;
import com.civilcraft.world.copies.land.Noise;
import java.util.List;
import java.util.function.Function;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/**
 * The land of F12: an island of cold sand in a grey sea that has the shape of one flight feather, two and a half thousand blocks long. A
 * pale line runs down the middle of it like the shaft and from that the dunes go off to both sides like barbs, combed down the wind. The
 * machine hangs over the shaft with the rail behind it, and behind its left wing stands the {@link FlightDune}.
 *
 * <p>Everything is worked out in the machine's own measure: {@code c} down the wind from its middle, which is north, and {@code s} to its
 * left, which is east. The wind only ever blows one way, from the quill to the tip.
 */
public final class FlightLand extends Land {
	/** The height of the flat sand and of the sea. */
	public static final int BASE = 48, SEA = 45;
	/** How far ahead of the machine's middle people step out, with the wind behind them. */
	public static final int AHEAD = 170;
	/** Where the rail begins and ends, and where the machine would come down. */
	public static final int RAIL_FROM = -36, RAIL_TO = 966, LANDS = -362;
	/** The ends of the feather: the point of the quill, where the vanes begin and the tip. */
	public static final int QUILL = -800, VANES = -560, TIP = 1900;

	/** Something that stands at a set spot on level sand, and how far that reaches from its middle. */
	public record Place(String name, int c, int s, int half) {
	}

	/** Where the keeper is met, across the rail from the hollow of the big dune. */
	public static final Place LAIR = new Place("flight_windbreak", 178, -190, 48);
	/** What was left or built along the way, from the near shore to the tip. */
	public static final List<Place> PLACES = List.of(new Place("flight_kite_winch", -330, 134, 26), new Place("flight_lifted_ship", -215, -182, 36), new Place("flight_first_tries", -205, 172, 40), new Place("flight_shed", 132, -85, 47),
		new Place("flight_boat_house", 352, -172, 50), new Place("flight_kite_winch", 1090, 0, 26), new Place("flight_lifted_ship", 1700, -108, 36));

	public static final int FLAT = 0, COMBED = 1, GREAT = 2, FACES = 3, SURF = 4;

	/** Half the width of the pale line, how far apart two barbs are along it and how far they lean down the wind. */
	private static final double SHAFT = 6, APART = 58, SWEEP = 1.3;
	/** Half the width of the feather on its narrow side, in the west, and on its wide one. */
	private static final double NARROW = 300, WIDE = 462;

	/** The blocks it is made of that the game does not have. */
	public record Palette(BlockState sand, BlockState shaft, BlockState black, BlockState shade, BlockState wet, BlockState pan, Function<String, BlockState> half, BlockState wisp, BlockState thin, Function<Integer, BlockState> ore,
		Machine.Palette machine) {
	}

	/** The middle of the machine. */
	public final int x, z;
	public final Machine machine;
	final FlightDune dune;
	final FlightFaces faces;
	private final FlightCamps camps;
	private final Palette p;
	private final List<SetPiece> pieces;
	private final BlockState tuft = b("short_dry_grass"), tall = b("tall_dry_grass"), dead = b("dead_bush"), drift = b("stripped_pale_oak_log[axis=z]"), greyWood = b("pale_oak_log[axis=z]"), acrossWood = b("pale_oak_log[axis=x]");
	private final BlockState post = b("spruce_fence"), east = b("spruce_fence[east=true]"), west = b("spruce_fence[west=true]"), lantern = b("lantern[hanging=true]");
	private final BlockState bed = b("bedrock"), water = b("water"), air = b("air"), ash = b("stripped_oak_log[axis=z]"), tie = b("stripped_spruce_log[axis=x]"), strap = b("polished_deepslate"), low, pale;

	public FlightLand(long seed, int arrivalX, int arrivalZ, Palette palette) {
		super(seed);
		this.x = arrivalX;
		this.z = arrivalZ - AHEAD;
		this.p = palette;
		this.machine = new Machine(x, z, BASE, palette.machine());
		this.dune = new FlightDune(seed);
		this.faces = new FlightFaces(seed, palette);
		this.low = palette.half().apply(Rigging.SAND);
		this.pale = palette.half().apply(Rigging.SHAFT);
		this.camps = new FlightCamps(this, palette);
		this.pieces = List.of(machine.piece(this::rail), camps.landing(), camps.tower());
	}

	/** Every box somebody left something in, but for those in structures. */
	public List<Machine.Store> stores() {
		List<Machine.Store> all = new java.util.ArrayList<>(machine.stores());
		all.addAll(camps.stores());
		return all;
	}

	/** Where the books lie at the landing and at the tower. */
	public BlockPos landingBook() {
		return camps.landingBook();
	}

	public BlockPos towerBook() {
		return camps.towerBook();
	}

	/** Whether a spot is in the ring at the landing, where the air comes up. */
	public boolean ring(double c, double s) {
		double far = Math.hypot(c - LANDS - 0.5, s - 0.5);
		return far > FlightCamps.ISLAND - 0.5 && far < FlightCamps.RING + 0.7;
	}

	/** Whether a spot, given in the machine's measure, is inside the wind sock over the keeper's place. */
	public static boolean sock(Vec3 m) {
		return m.x > LAIR.c - 43 && m.x < LAIR.c - 2 && Math.abs(m.z - LAIR.s - 0.5) < 9 && m.y > 28 && m.y < 50;
	}

	/** Where the nests are. */
	public List<BlockPos> nests() {
		return faces.nests(this);
	}

	/** Back from the machine's middle and to its left, for a spot of the world. */
	public int c(int wz) {
		return z - wz;
	}

	public int s(int wx) {
		return wx - x;
	}

	/** A block given in the machine's measure. */
	public BlockPos at(int c, int h, int s) {
		return new BlockPos(x + s, BASE + h, z - c);
	}

	/** The same for a spot between blocks, {@code h} over the face of the flat sand. */
	public Vec3 spot(double c, double h, double s) {
		return new Vec3(x + s, BASE + 1 + h, z + 1 - c);
	}

	/** A spot of the world in the machine's measure: down the wind, over the face of the flat sand and to the left. */
	public Vec3 measure(Vec3 at) {
		return new Vec3(z + 1 - at.z, at.y - BASE - 1, at.x - x);
	}

	/** Whether the land itself is there, {@code h} blocks over the flat sand: dunes, the big one round its hollow and the high faces. */
	public boolean stands(int c, int s, double h) {
		if (dune.top(c, s) > 0 && dune.solid(c, s, (int) Math.floor(h) + 1) || faces.top(c, s) > h) {
			return true;
		}
		double mc = c + 0.5, ms = s + 0.5;
		return ground(mc, ms, coast(mc, ms)) > 2 * h;
	}

	/** How high the land is to stand on under somebody {@code h} blocks over the flat sand. What hangs over them does not count. */
	public double floor(int c, int s, double h) {
		double mc = c + 0.5, ms = s + 0.5, floor = ground(mc, ms, coast(mc, ms)) / 2.0;
		int top = dune.top(c, s), under = dune.under(c, s);
		if (top > 0) {
			floor = Math.max(floor, under > 0 && h + 1.6 < under / 2.0 ? dune.floor(c, s) / 2.0 : top / 2.0);
		}
		return Math.max(floor, faces.top(c, s));
	}

	@Override
	public int seaLevel() {
		return SEA;
	}

	@Override
	public List<SetPiece> pieces() {
		return pieces;
	}

	// how it lies

	/** Where the middle line runs. Towards the tip the feather bends a little. */
	static double shaft(double c) {
		return c < 1000 ? 0 : -0.00021 * (c - 1000) * (c - 1000);
	}

	/** Half the width of the pale line. */
	private static double shaftWide(double c) {
		if (c < VANES) {
			double t = (c - QUILL) / 46.0;
			return c < QUILL ? 0 : 8.5 * Math.sqrt(1 - Math.pow(1 - Math.min(1, t), 2));
		}
		return 8.5 - 2.5 * Noise.step(VANES, -420, c) - 4 * Noise.step(1000, TIP - 60, c);
	}

	/** How far down the wind the barb through a place leaves the shaft. */
	private double root(double c, double away) {
		return c - away * SWEEP + 0.00042 * away * away + 7 * Noise.at(seed + 51, c, away, 150);
	}

	/** How far inside the coast a place is, in blocks. Less than nought is the sea. */
	public double coast(double c, double s) {
		double off = s - shaft(c), away = Math.abs(off), quill = shaftWide(c) + 3 - away;
		if (c < VANES - 40) {
			return quill;
		}
		long side = off < 0 ? 1 : 2;
		double t = (c - VANES) / (TIP - VANES), full = t <= 0 ? 0 : t < 0.17 ? Math.pow(t / 0.17, 0.72) : t < 0.7 ? 1 : t >= 1 ? 0 : Math.sqrt(1 - Math.pow((t - 0.7) / 0.3, 2));
		double wide = (off < 0 ? NARROW : WIDE) * full;
		double root = root(c, away) / APART, f = root - Math.floor(root);
		long k = (long) Math.floor(root);
		// The barbs end one after the other, some longer than others, and here and there two of them have come apart.
		double end = wide + 30 * (barb(f) - 0.5) + 34 * (Noise.unit(Noise.hash(seed + 52, k, side)) - 0.5) + 7 * Noise.at(seed + 53, c, s, 26);
		double in = end - away;
		for (int split = 0; split <= 1; split++) {
			long at = k + split;
			double roll = Noise.unit(Noise.hash(seed + 54, at, side));
			if (roll < (off < 0 ? 0.17 : 0.24) && at * APART > -430 + (off < 0 ? 0 : 120) && at * APART < 1500 && !(off > 0 && at * APART > -560 && at * APART < 420)) {
				double deep = wide * (0.34 + 0.24 * Noise.unit(Noise.hash(seed + 55, at, side))), from = wide - deep, gap = Math.abs(root - at) * APART * 0.61;
				double open = away < from ? -30 : 15 * Math.pow(Math.min(1, (away - from) / deep), 0.7);
				in = Math.min(in, gap - open + 10 * Math.max(0, (from + 20 - away) / 20));
			}
		}
		return Math.max(in, quill);
	}

	/** The shape of a barb across the wind: up slowly, a sharp edge and down quickly. */
	private static double barb(double f) {
		return f < 0.68 ? Math.pow(f / 0.68, 1.35) : Math.pow(1 - (f - 0.68) / 0.32, 1.15);
	}

	/** How much the dunes may rise here: nothing round the machine, its shadow and the rail, all of it well out. */
	private double open(double c, double s) {
		double away = Math.abs(s - shaft(c));
		double flat = Math.max(Math.max(-134 - c, c - 96), Math.max(-216 - s, s - 372));
		double open = Noise.step(4, 90, flat) * Noise.step(15, 74, away) * round(LAIR, c, s);
		for (Place place : PLACES) {
			open *= round(place, c, s);
		}
		// Where people step out and where the machine would come down it is a plain beach.
		double way = Math.max(Math.max(-470 - c, c + 130), away - 96);
		return open * (0.1 + 0.9 * Noise.step(0, 110, way));
	}

	/** The sand is level under a place and rises again a little way off. */
	private static double round(Place place, double c, double s) {
		return Noise.step(0, 46, Math.max(Math.abs(c - place.c), Math.abs(s - place.s)) - place.half);
	}

	/** How high the barb dunes are at a place, in blocks over the flat sand. */
	private double combed(double c, double s, double coast) {
		double open = open(c, s) * Noise.step(16, 96, coast);
		if (open <= 0) {
			return 0;
		}
		double away = Math.abs(s - shaft(c)), root = root(c, away) / APART;
		long k = (long) Math.floor(root);
		double high = (2.4 + 9.5 * Noise.step(36, 250, away)) * (0.62 + 0.76 * Noise.unit(Noise.hash(seed + 56, k, s < 0 ? 1 : 2))) * (1 + 0.42 * Noise.at(seed + 57, c, s, 130));
		return open * high * barb(root - k) + open * 1.1 * Noise.at(seed + 58, c, s, 44);
	}

	/** A line of the comb: 1 on it, falling off to 0 between two. */
	private double comb(double c, double away) {
		double v = root(c, away) / (APART / 11);
		return 1 - 2 * Math.abs(v - Math.floor(v) - 0.5);
	}

	/** The height of the open ground in half blocks over the flat sand, without the big dune and the high faces. */
	private int ground(double c, double s, double coast) {
		if (coast < 0) {
			return (int) Math.round(2 * (-3.6 + Math.max(-17, 0.14 * coast - 2.4 * (1 - Math.exp(coast / 9)) + 1.6 * Noise.at(seed + 59, c, s, 60))));
		}
		double beach = -3.4 + 3.4 * Noise.step(0, 52, coast), away = Math.abs(s - shaft(c)), dome = away < shaftWide(c) && c < VANES + 30 ? 2.2 * (1 - Math.pow(away / shaftWide(c), 2)) : 0;
		double h = c < VANES + 30 ? Math.max(beach * (1 - Noise.step(0, 1, dome)), -0.6) + dome : beach + combed(c, s, coast);
		if (h > 0.9 && comb(c, away) > 0.52) {
			h += 0.5;
		}
		return (int) Math.round(2 * h);
	}

	/** The top of whatever is there, in half blocks over the flat sand. */
	private int top(int c, int s) {
		double coast = coast(c + 0.5, s + 0.5);
		int ground = ground(c + 0.5, s + 0.5, coast), over = Math.max(dune.top(c, s), 2 * faces.top(c, s));
		return over > 0 ? Math.max(ground, over) : ground;
	}

	@Override
	public int surface(int wx, int wz) {
		int c = c(wz), s = s(wx), top = BASE + Math.floorDiv(top(c, s), 2);
		if (Math.abs(s) <= 1 && c >= RAIL_FROM && c <= RAIL_TO && dune.top(c, s) == 0) {
			return BASE + 2;
		}
		for (SetPiece piece : pieces) {
			top = piece.surface(wx, wz, top);
		}
		return top;
	}

	@Override
	public int biome(int wx, int wz) {
		int c = c(wz), s = s(wx);
		if (coast(c, s) < 22) {
			return SURF;
		}
		if (dune.top(c, s) > 6) {
			return GREAT;
		}
		if (faces.near(c, s) < 26) {
			return FACES;
		}
		return open(c, s) < 0.25 ? FLAT : COMBED;
	}

	// laying it

	@Override
	public void column(Column c) {
		int lc = c(c.z), ls = s(c.x);
		double mc = lc + 0.5, ms = ls + 0.5, coast = coast(mc, ms), away = Math.abs(ms - shaft(mc));
		int half = ground(mc, ms, coast), top = BASE + Math.floorDiv(half, 2);
		c.set(c.minY, bed);
		int cover = 4 + (int) (2.5 * Noise.at(seed + 60, c.x, c.z, 30));
		for (int y = c.minY + 1; y <= top - cover; y++) {
			c.set(y, bed(c.x, y, c.z));
		}
		BlockState skin = skin(mc, ms, away, coast, half);
		c.fill(top - cover + 1, top, coast < 0 ? p.wet() : p.sand());
		c.set(top, skin);
		if ((half & 1) == 1 && coast > 0) {
			c.set(top + 1, skin == p.shaft() ? pale : low);
		}
		if (coast < 12 && top < SEA) {
			c.fill(top + 1, SEA, water);
			foam(c, mc, ms, coast);
		}
		if (dune.top(lc, ls) > 0) {
			wave(c, lc, ls);
		} else {
			spray(c, lc, ls);
		}
		faces.lay(c, lc, ls, BASE);
		rail(c);
		lamp(c, lc, ls);
		if (coast > 30) {
			streamers(c, lc, ls, coast);
		}
	}

	/** Old sand gone to stone, in beds that lean down the wind with a dark one every so often. */
	private BlockState bed(int wx, int y, int wz) {
		int bent = y * 2 + (int) (7 * Noise.at(seed + 61, wx, wz, 120)) + (int) ((wz - z) * 0.05);
		return Math.floorMod(bent, 23) == 0 && Noise.at(seed + 62, wx, y, wz, 12) > -0.15 ? p.black() : p.pan();
	}

	/** What lies on top: the pale shaft, dark lines where the heavy sand has stayed behind, the shadow and what the sea has wetted. */
	private BlockState skin(double c, double s, double away, double coast, int half) {
		if (away < shaftWide(c) + 0.5 * Noise.at(seed + 63, c, s, 5)) {
			return p.shaft();
		}
		if (coast < 0) {
			return coast < -30 && Noise.at(seed + 64, c, s, 40) > 0.1 ? p.pan() : p.wet();
		}
		if (coast < 13 + 6 * Noise.at(seed + 65, c, s, 34)) {
			return p.wet();
		}
		if (half == 0 && machine.shades((int) Math.floor(c), (int) Math.floor(s))) {
			return p.shade();
		}
		// Heavy sand lies in the lee of every barb and in thin broken lines in between.
		double root = root(c, away) / APART, f = root - Math.floor(root), v = root(c, away) / (APART / 4), g = v - Math.floor(v), broken = Noise.at(seed + 66, c * 0.6, s * 0.6, 18);
		if (half > 3 && f > 0.72 && f < 0.93 && broken > -0.35 || g < 0.075 && broken > 0.02) {
			return p.black();
		}
		return g > 0.5 && g < 0.6 && broken < -0.12 ? p.shaft() : p.sand();
	}

	/** Lines of foam where the sea is shallow. They have stopped too. */
	private void foam(Column c, double mc, double ms, double coast) {
		double line = coast + 3 * Noise.at(seed + 67, mc, ms, 22), gaps = Noise.at(seed + 68, mc, ms, 13);
		for (int i = 0; i < 4; i++) {
			double at = -1.5 - 8.5 * i - 1.8 * i * i;
			if (Math.abs(line - at) < 0.75 - 0.08 * i && gaps > -0.3 + 0.16 * i) {
				c.set(SEA, p.shaft());
			}
		}
	}

	/** The big dune: sand on every side of it and old sand gone to stone inside. */
	private void wave(Column c, int lc, int ls) {
		int top = dune.top(lc, ls), under = dune.under(lc, ls), floor = under == 0 ? top : dune.floor(lc, ls);
		if (floor > 1) {
			body(c, lc, ls, 1, floor, 0, under == 0 ? 2 : 0);
		}
		if (under > 0) {
			body(c, lc, ls, under / 2 + 1 + (under & 1), top, 1, 2);
		}
	}

	private void body(Column c, int lc, int ls, int from, int half, int below, int above) {
		int to = half / 2, low1 = dune.along(lc, ls, below), high1 = dune.along(lc, ls, above);
		for (int h = from; h <= to; h++) {
			boolean deep = to - h > 5 && (below == 0 || h - from > 4) && dune.solid(lc - 6, ls, h) && dune.solid(lc + 6, ls, h) && dune.solid(lc, ls - 6, h) && dune.solid(lc, ls + 6, h);
			c.set(BASE + h, deep ? bed(c.x, BASE + h, c.z) : line(lc, ls, h, below == 1 && h - from < to - h ? low1 : high1, h == to || below == 1 && h == from));
		}
		if ((half & 1) == 1 && half > 1) {
			c.set(BASE + to + 1, this.low);
		}
	}

	/** The lines that run up the skin of the big dune, round its hollow and over its top, pale with a dark edge down the wind. */
	private BlockState line(int lc, int ls, int h, int along, boolean skin) {
		double f = FlightDune.part(lc + 0.5, along, FlightDune.BARB), broken = Noise.at(seed + 69, lc * 0.5 - along * 0.6, along * 0.35, 16);
		if (f < 0.13 && broken > -0.42) {
			return p.shaft();
		}
		return f < 0.24 && broken > -0.05 || !skin && f > 0.55 && f < 0.6 && broken > 0.2 ? p.black() : p.sand();
	}

	/** Lumps of sand that flew off the edge and have not come down. */
	private void spray(Column c, int lc, int ls) {
		int lip = dune.lip(lc), off = lip == Integer.MAX_VALUE ? 0 : lip - ls;
		if (off < 1 || off > 20) {
			return;
		}
		int edge = dune.lipHigh(lc);
		for (int h = Math.max(14, edge - 46); h < edge + 30; h++) {
			double roll = Noise.unit(Noise.hash(seed + 70, lc * 431L + ls, h));
			if (roll < 0.016 * (1 - off / 21.0) * (1 - Math.abs(h - edge + 6) / 44.0)) {
				c.set(BASE + h, roll < 0.004 ? p.shaft() : p.sand());
			} else if (roll > 1 - 0.014 * (1 - off / 21.0)) {
				c.set(BASE + h, low);
			}
		}
	}

	/** A thousand blocks of rail: two boards on edge with an iron strap between them, on a sleeper every eight. */
	void rail(Column c) {
		int lc = c(c.z), ls = s(c.x);
		if (lc < RAIL_FROM || lc > RAIL_TO) {
			return;
		}
		if (Math.floorMod(lc, 8) == 0 && Math.abs(ls) <= 4) {
			c.set(BASE + 1, tie);
		}
		if (Math.abs(ls) <= 1) {
			c.set(BASE + 1, ash);
			c.set(BASE + 2, ls == 0 ? strap : ash);
		}
	}

	/** Somebody has hung a lamp beside the rail every so often where it runs under the big dune. */
	private void lamp(Column c, int lc, int ls) {
		int side = Integer.signum(ls), off = Math.abs(ls);
		if (off != 7 && off != 8 || Math.floorMod(lc, 36) != (side > 0 ? 0 : 18) || dune.under(lc, 0) == 0 || dune.floor(lc, ls) > 1 || dune.floor(lc, side * 8) > 1) {
			return;
		}
		if (off == 8) {
			c.fill(BASE + 1, BASE + 5, post);
			c.set(BASE + 6, side > 0 ? west : east);
		} else {
			c.set(BASE + 6, side > 0 ? east : west);
			c.set(BASE + 5, lantern);
		}
	}

	/** Sand that streams off the tops in lines and hangs in the air behind them. */
	private void streamers(Column c, int lc, int ls, double coast) {
		double mc = lc + 0.5, ms = ls + 0.5, away = Math.abs(ms - shaft(mc)), root = root(mc, away) / APART, f = root - Math.floor(root);
		int wave = dune.top(lc, ls);
		if (wave == 0 && f > 0.66) {
			// The edge this column lies behind, and whether a line leaves it at this width.
			double back = (f - 0.68) * APART;
			long id = Noise.hash(seed + 74, (long) Math.floor(root), ls);
			double length = 5 + 26 * Math.pow(Noise.unit(id), 2);
			if (Noise.unit(Noise.mix(id + 1)) < 0.3 && back < length) {
				double edge = combed(mc - back, ms, coast);
				if (edge > 4.5) {
					wisp(c, BASE + 1 + (int) Math.round(edge + 0.6 - back * 0.05), back / length, Noise.mix(id + Math.floorDiv(lc, 3)));
				}
			}
		}
		if (wave > 0) {
			// Off the shoulder of the big dune they go on level over the whole of its top.
			double side = ms - FlightDune.crest(mc);
			if (side > -34 && side < 46 && lc > 128 && lc < 470) {
				for (int layer = 0; layer < 4; layer++) {
					long id = Noise.hash(seed + 75, ls, layer);
					double from = 128 + 46 * Noise.unit(Noise.mix(id + 1)) + 60 * layer * Noise.unit(Noise.mix(id + 3)), length = 60 + 190 * Noise.unit(Noise.mix(id + 2));
					if (Noise.unit(id) < 0.12 && mc > from && mc < from + length) {
						int y = BASE + (int) Math.round(FlightDune.high(from) * (1 - 0.0011 * side * side / 4) + 1.5 + 2.4 * layer + 1.6 * Math.sin(mc / 23 + layer * 2 + side / 9));
						if (y > BASE + wave / 2 + 2) {
							wisp(c, y, (mc - from) / length, Noise.mix(id + 5 + Math.floorDiv(lc, 4)));
						}
					}
				}
			}
		}
	}

	private void wisp(Column c, int y, double far, long roll) {
		if (Noise.unit(roll) > far * 0.9 && c.get(y).isAir()) {
			c.set(y, far + 0.3 * Noise.unit(Noise.mix(roll + 9)) < 0.55 ? p.wisp() : p.thin());
		}
	}

	// what lies about

	@Override
	public void dress(Dresser d) {
		d.scatter(2.2, COMBED, (px, py, pz) -> tufts(d, px, pz, 7));
		d.scatter(0.9, GREAT, (px, py, pz) -> tufts(d, px, pz, 5));
		d.scatter(1.1, FACES, (px, py, pz) -> tufts(d, px, pz, 5));
		d.scatter(0.22, COMBED, (px, py, pz) -> hangs(d, px, pz));
		d.scatter(0.16, FACES, (px, py, pz) -> hangs(d, px, pz));
		d.scatter(0.1, FLAT, (px, py, pz) -> hangs(d, px, pz));
		d.scatter(0.55, SURF, (px, py, pz) -> wrack(d, px, py, pz));
	}

	/** Dry grass in the lee of a dune, more of it the steeper that is. */
	private void tufts(Dresser d, int px, int pz, int count) {
		for (int i = 0; i < count; i++) {
			int tx = px + d.range(-5, 5), tz = pz + d.range(-4, 4);
			if (!d.reaches(tx, tz) || !d.reaches(tx, tz + 3)) {
				continue;
			}
			int ty = d.top(tx, tz) + 1;
			BlockState under = d.get(tx, ty - 1, tz);
			if (d.top(tx, tz + 3) + 1 > ty && (under.is(p.sand().getBlock()) || under.is(p.black().getBlock())) && d.get(tx, ty, tz).isAir()) {
				d.set(tx, ty, tz, d.random.nextInt(5) == 0 ? dead : d.random.nextInt(3) == 0 ? tall : tuft);
			}
		}
	}

	/** Something that was blown up and has not come down: a length of wood or a few flat stones, a block over the sand. */
	private void hangs(Dresser d, int px, int pz) {
		int y = 0;
		for (int i = -2; i <= 2; i++) {
			y = Math.max(y, d.reaches(px, pz + i) ? d.top(px, pz + i) + 2 : 0);
		}
		int kind = d.random.nextInt(4), long_ = kind < 2 ? d.range(2, 5) : d.range(1, 3);
		for (int i = 0; i < long_; i++) {
			if (kind < 2) {
				d.soft(px, y, pz + i - 2, kind == 0 ? drift : greyWood);
			} else {
				d.soft(px + d.range(-2, 2), y + d.range(0, 1), pz + d.range(-2, 2), kind == 2 ? pale : low);
			}
		}
	}

	/** What the sea has left along its edge. */
	private void wrack(Dresser d, int px, int py, int pz) {
		if (py - 1 < SEA || py - 1 > BASE - 1) {
			return;
		}
		boolean along = d.random.nextBoolean();
		int kind = d.random.nextInt(5);
		for (int i = 0; i < (kind < 3 ? d.range(2, 6) : 1); i++) {
			int tx = px + (along ? i : 0), tz = pz + (along ? 0 : i);
			if (d.reaches(tx, tz) && Math.abs(d.top(tx, tz) + 1 - py) <= 1) {
				d.soft(tx, d.top(tx, tz) + 1, tz, kind < 3 ? along ? acrossWood : greyWood : kind == 3 ? pale : b("barrel[facing=up]"));
			}
		}
	}
}
