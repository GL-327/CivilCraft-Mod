package com.civilcraft.world.copies.piece;

import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.land.Column;
import com.civilcraft.world.copies.land.Dresser;
import com.civilcraft.world.copies.land.Land;
import com.civilcraft.world.copies.land.Noise;
import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;

/**
 * The land of F11. A white desert with chalk standing in it, the pyramid in the middle and everything it is built from to the south: the
 * streets of the people who build it, the cliff the stone is cut from and a river with a strip of green on each side. Somebody who steps
 * out does so between the streets and the cliff, with the whole south side of the pyramid before them.
 */
public final class PyramidLand extends Land {
	public static final int BASE = 40;
	/** How far south of the middle of the pyramid people step out. */
	public static final int SOUTH = 640;
	/** The river: how far south its middle is, half its width and how far from its middle the green goes. */
	public static final int RIVER = 884, WATER = 24, GREEN = 92;
	/** The height the river stands at under the desert. */
	public static final int DEEP = 3;
	/** Half the width of the road from the quay to the masons' door. */
	static final int ROAD = 4;

	public static final int DESERT = 0, WORKS = 1, STRIP = 2, CLIFFS = 3, STREETS = 4;

	/** A post with an arm and a bob on a line: where it stands from the middle of the pyramid, which way its arm goes, how high it is and how long the line. */
	private record Gallows(int dx, int dz, int arm, int high, double line) {
	}

	/** Two of them stand to the left and right of the view people have when they step out. The others are wherever somebody might stop. */
	private static final List<Gallows> GALLOWS = List.of(new Gallows(-9, SOUTH - 9, 1, 7, 3.4), new Gallows(8, SOUTH - 9, -1, 7, 3.4), new Gallows(-7, 566, 1, 6, 2.6), new Gallows(-7, 706, 1, 6, 2.6), new Gallows(6, 762, -1, 6, 2.6),
		new Gallows(-7, 846, 1, 6, 2.6), new Gallows(-13, 517, 1, 7, 3.4), new Gallows(12, 517, -1, 7, 3.4), new Gallows(-27, -27, 1, 8, 4.4), new Gallows(26, -27, -1, 8, 4.4), new Gallows(-27, 26, 1, 8, 4.4), new Gallows(26, 26, -1, 8, 4.4),
		new Gallows(520, -512, -1, 7, 3.4), new Gallows(511, 520, -1, 7, 3.4), new Gallows(-521, 511, 1, 7, 3.4), new Gallows(-512, -521, 1, 7, 3.4));

	/** The middle of the pyramid. */
	public final int x, z;
	public final Pyramid pyramid;
	public final WorkTown town;
	public final Quarry quarry;
	private final List<SetPiece> pieces;
	private final Pyramid.Palette p;
	private final SetPiece town0, quarry0;
	private final BlockState bed = b("bedrock"), deep = b("calcite"), flint = b("tuff"), water = b("water"), mud = b("mud"), silt = b("packed_mud"), grass = b("grass_block"), soil = b("farmland[moisture=7]"),
		reed = b("sugar_cane"), log = b("stripped_oak_log[axis=x]"), tuft = b("short_dry_grass"), dead = b("dead_bush"), green = b("short_grass"), tall = b("bush"), stone = b("sandstone_slab"),
		trunk = b("jungle_log"), frond = b("jungle_leaves[persistent=true]"), leaves = b("azalea_leaves[persistent=true]"), bark = b("mangrove_log"), pole = b("stripped_oak_log"), beam = b("oak_slab");

	public PyramidLand(long seed, int arrivalX, int arrivalZ, Pyramid.Palette palette) {
		super(seed);
		this.x = arrivalX;
		this.z = arrivalZ - SOUTH;
		this.p = palette;
		this.pyramid = new Pyramid(seed, x, z, BASE, palette);
		this.town = new WorkTown(seed, x - 344, z + 596, BASE, palette);
		this.quarry = new Quarry(seed, x + 132, z + 584, BASE, palette);
		this.town0 = town.piece();
		this.quarry0 = quarry.piece();
		this.pieces = List.of(pyramid.piece(GALLOWS.stream().map(this::hook).toList()), town0, quarry0);
	}

	@Override
	public int seaLevel() {
		return 0;
	}

	/** The fields are somebody's, and whatever stands out in the dunes stands a good way from any water. */
	@Override
	public double minds(int x, int z, int half) {
		return river(x, z) < GREEN + 24 + half ? 1000 : 0;
	}

	@Override
	public List<SetPiece> pieces() {
		return pieces;
	}

	private Bobs.Hook hook(Gallows g) {
		return new Bobs.Hook(new BlockPos(x + g.dx + 2 * g.arm, foot(g) + g.high - 1, z + g.dz), g.line);
	}

	/** The first block over the ground where one of them stands. The desert round the pyramid is level, and so is the field. */
	private static int foot(Gallows g) {
		return BASE + 1 + (Math.max(Math.abs(g.dx), Math.abs(g.dz)) < Pyramid.FIELD ? Pyramid.TOP : 0);
	}

	private void gallows(Dresser d) {
		for (Gallows g : GALLOWS) {
			int gx = x + g.dx, gz = z + g.dz, y = foot(g);
			if (gx < d.x0 || gx > d.x0 + 15 || gz < d.z0 || gz > d.z0 + 15) {
				continue;
			}
			d.post(gx, y, gz, g.high + 1, pole);
			d.set(gx, y, gz, p.casing());
			d.set(gx, y - 1, gz, p.casing());
			for (int i = 1; i <= 3; i++) {
				d.set(gx + i * g.arm, y + g.high, gz, log);
			}
			d.set(gx + g.arm, y + g.high - 1, gz, b("oak_stairs[half=top,facing=" + (g.arm > 0 ? "west" : "east") + "]"));
		}
	}

	// how it lies

	/** How far from anything that wants level ground: 0 beside it, 1 well out in the desert. */
	private double away(double dx, double dz) {
		double near = Math.max(Math.abs(dx), Math.abs(dz)) - Pyramid.HALF - Pyramid.ROUND - 10;
		near = Math.min(near, Math.hypot(dx, dz - SOUTH) - 70);
		near = Math.min(near, Math.max(Math.abs(dx) - 90, Math.abs(dz - 700) - 180));
		near = Math.min(near, town0.outside((int) (x + dx), (int) (z + dz)) - 12);
		return Noise.step(20, 240, near);
	}

	/** How far a place is from the middle of the river. */
	public double river(double wx, double wz) {
		double dx = wx - x, bend = 30 * Noise.at(seed + 21, dx, 0, 430) + 9 * Noise.at(seed + 22, dx, 0, 120);
		// Past the works it is straight, so that the quay is where the road ends.
		bend *= Noise.step(50, 200, Math.abs(dx));
		return Math.abs(wz - z - RIVER - bend);
	}

	/** How high the chalk stands over the sand here, in cliffs with a shelf half way up. */
	private double chalk(double wx, double wz, double away) {
		double m = Noise.at(seed + 23, wx, wz, 560) + 0.24 * Noise.at(seed + 24, wx, wz, 85) + 0.08 * Noise.at(seed + 25, wx, wz, 22) - (1 - away) * 0.6;
		return 30 * Noise.step(0.34, 0.37, m) + (26 + 8 * Noise.at(seed + 26, wx, wz, 60)) * Noise.step(0.50, 0.54, m);
	}

	/** The cliff that the quarry is cut into, over the desert. It ends in steep sides all round but for the west. */
	private double cliff(double wx, double wz) {
		double out = quarry0.outside((int) wx, (int) wz);
		if (out > 90) {
			return 0;
		}
		double rough = 12 * Noise.at(seed + 27, wx, wz, 34) + 5 * Noise.at(seed + 28, wx, wz, 11), t = 1 - Noise.step(16, 26, out + rough), u = 1 - Noise.step(34, 46, out + rough);
		return Quarry.CLIFF * (0.55 * t + 0.45 * u) * Noise.step(0, 30, wx - quarry.x + 40 * Noise.step(0.16, 0.46, Math.abs((wz - quarry.z) / (double) Quarry.DEEP - 0.5)));
	}

	private double dunes(double wx, double wz) {
		double big = Noise.ridge(seed + 29, wx * 0.72 + wz * 0.42, wz * 1.15 - wx * 0.3, 230), small = Noise.ridge(seed + 30, wx * 0.8 + wz * 0.4, wz * 1.2 - wx * 0.3, 74);
		return 19 * big * big + 6 * small * big + 2 * Noise.at(seed + 31, wx, wz, 40);
	}

	/** A pillar of chalk that the wind has cut in under: where its middle is, how wide its cap and its foot are and how high it stands. */
	private record Pillar(double far, double cap, double foot, int high) {
	}

	private Pillar pillar(int wx, int wz, double away) {
		if (away < 0.7) {
			return null;
		}
		Noise.Cell cell = Noise.cell(seed + 32, wx, wz, 96);
		if (cell.roll(1) > 0.34) {
			return null;
		}
		double cap = 5 + 8 * cell.roll(2), far = Math.hypot(wx - cell.x(), (wz - cell.z()) * (0.8 + 0.4 * cell.roll(5))) + 1.8 * Noise.at(seed + 33, wx, wz, 7);
		return far > cap ? null : new Pillar(far, cap, cap * (0.35 + 0.3 * cell.roll(3)), 8 + (int) (17 * cell.roll(4)));
	}

	/** The height of the land without its pieces and without the pillars. */
	private double own(int wx, int wz) {
		double dx = wx + 0.5 - x, dz = wz + 0.5 - z, away = away(dx, dz), river = river(wx, wz), flat = 1 - Noise.step(GREEN + 10, GREEN + 130, river);
		double cliff = cliff(wx, wz);
		double y = BASE + 0.7 * Noise.at(seed + 34, wx, wz, 60) * Noise.step(30, 60, Math.hypot(dx, dz - SOUTH));
		if (away > 0 && flat < 1) {
			double open = away * (1 - flat);
			y += open * dunes(wx, wz) + chalk(wx, wz, open);
		}
		if (river < GREEN) {
			// The fields lie a block under the sand, and the banks go down from them.
			y = Math.min(y, BASE - 1 + Noise.step(GREEN - 14, GREEN, river));
			if (river < WATER + 7) {
				y = river >= WATER ? BASE - 1 - (WATER + 7 - river) / 7 * (DEEP - 1) : BASE - DEEP - 1 - 5.5 * (1 - river * river / (WATER * WATER));
			}
		}
		return cliff > 0 ? Math.max(y, BASE + cliff) : y;
	}

	@Override
	public int surface(int wx, int wz) {
		if (quarry0.covers(wx, wz)) {
			return BASE + quarry.top(wx, wz);
		}
		SetPiece great = pieces.getFirst();
		if (great.covers(wx, wz) && great.outside(wx, wz) <= 0) {
			return BASE + pyramid.walk(wx, wz) / 2;
		}
		int own = (int) Math.round(own(wx, wz));
		Pillar pillar = pillar(wx, wz, away(wx - x, wz - z));
		own += pillar == null || river(wx, wz) < GREEN + 20 ? 0 : pillar.high;
		return town0.surface(wx, wz, great.surface(wx, wz, own));
	}

	@Override
	public int biome(int wx, int wz) {
		if (quarry0.covers(wx, wz)) {
			return CLIFFS;
		}
		if (town0.covers(wx, wz)) {
			return STREETS;
		}
		if (pieces.getFirst().covers(wx, wz)) {
			return WORKS;
		}
		if (river(wx, wz) < GREEN + 8 && cliff(wx, wz) < 1) {
			return STRIP;
		}
		double away = away(wx - x, wz - z);
		return cliff(wx, wz) > 8 || chalk(wx, wz, away * Noise.step(GREEN + 10, GREEN + 130, river(wx, wz))) > 8 ? CLIFFS : DESERT;
	}

	// laying it

	@Override
	public void column(Column c) {
		double own = own(c.x, c.z), river = river(c.x, c.z), dx = c.x + 0.5 - x, dz = c.z + 0.5 - z, away = away(dx, dz);
		int top = (int) Math.round(own);
		boolean green = river < GREEN && own < BASE + 0.6;
		c.set(c.minY, bed);
		for (int y = c.minY + 1; y <= top; y++) {
			// Chalk in beds, with a thin line of flint every so often, and older chalk under it.
			int bent = y + (int) (3 * Noise.at(seed + 35, c.x, c.z, 90));
			c.set(y, Math.floorMod(bent, 17) == 0 && Noise.at(seed + 36, c.x, y, c.z, 9) > -0.1 ? flint : y < 8 + 5 * Noise.at(seed + 37, c.x, c.z, 70) ? deep : p.chalk());
		}
		double bare = Noise.at(seed + 38, c.x, c.z, 26) * 0.5 + (own - BASE > 12 ? Math.abs(own - own(c.x + 2, c.z)) + Math.abs(own - own(c.x, c.z + 2)) : 0) * 0.35;
		int cover = green ? 0 : bare > 0.75 ? 0 : 3 + (int) (2 * Noise.unit(Noise.hash(seed, c.x, c.z, 39)));
		if (cover > 0) {
			c.fill(Math.max(c.minY + 1, top - cover + 1), top, p.sand());
		}
		if (green) {
			strip(c, top, river, dx, dz);
		} else {
			Pillar pillar = pillar(c.x, c.z, away);
			if (pillar != null && river >= GREEN + 20) {
				pillar(c, top, pillar);
			}
			road(c, top, dx, dz);
		}
	}

	private void pillar(Column c, int top, Pillar pillar) {
		// A foot, a waist where the sand blows and a cap that hangs over it.
		int cap = top + pillar.high, waist = top + Math.max(3, pillar.high / 2);
		double over = (pillar.far - pillar.foot) / Math.max(1, pillar.cap - pillar.foot);
		int from = pillar.far <= pillar.foot ? top + 1 : waist + (int) (over * over * pillar.high * 0.18), crown = cap - (int) (Math.pow(pillar.far / pillar.cap, 4) * pillar.high * 0.34);
		for (int y = from; y <= crown; y++) {
			c.set(y, Math.floorMod(y - top, 6) == 2 && Noise.at(seed + 40, c.x, y, c.z, 5) > 0.1 ? p.casing() : p.chalk());
		}
		if (pillar.far <= pillar.foot + 2 && pillar.far > pillar.foot && Noise.unit(Noise.hash(seed, c.x, c.z, 41)) < 0.5) {
			c.set(top + 1, p.chalk());
		}
	}

	/** The way everything came: from the quay up to the doorway people step out of and on to the masons' door, with sleepers let into it. */
	private void road(Column c, int top, double dx, double dz) {
		double off = Math.abs(dx);
		boolean south = off < ROAD + 1 && dz > Pyramid.HALF + 14 && dz < RIVER;
		// The branch from the quarry to the foot of the ramp at the south east corner.
		double t = Math.clamp((dx - 60) / 444, 0, 1), line = SOUTH + 12 - 100 * Noise.step(0, 1, t);
		boolean east = dx > 0 && dx < 512 && Math.abs(dz - line) < ROAD && dz < SOUTH + 18;
		if (!south && !east) {
			return;
		}
		if (Noise.at(seed + 42, c.x, c.z, 15) > 0.42) {
			return;
		}
		int along = (int) Math.floor(south ? dz : dx);
		double across = south ? off : Math.abs(dz - line);
		c.set(top, across > ROAD - 0.6 ? p.core() : Math.floorMod(along, 5) == 0 && across < 3 ? south ? log : b("stripped_oak_log[axis=z]") : silt);
	}

	/** The river, its banks and the fields, with a ditch every nine blocks and a bank to walk on between two lots. */
	private void strip(Column c, int top, double river, double dx, double dz) {
		if (Math.abs(dx) < 26 && dz < RIVER && quay(c, top, (int) Math.floor(dx), (int) Math.floor(dz - RIVER + WATER))) {
			return;
		}
		if (river < WATER) {
			c.fill(top - 2, top, mud);
			c.fill(top + 1, BASE - DEEP, water);
			return;
		}
		if (river < WATER + 7) {
			c.fill(top - 2, top, silt);
			c.set(top, river > WATER + 4 ? grass : mud);
			return;
		}
		c.fill(top - 3, top, silt);
		c.set(top, grass);
		boolean road = Math.abs(dx) < ROAD + 3;
		if (road) {
			c.set(top, Math.abs(dx) < ROAD ? silt : p.core());
			return;
		}
		double edge = GREEN - 12 + 6 * Noise.at(seed + 43, c.x, c.z, 19);
		if (river < WATER + 13 || river > edge) {
			if (river > edge && Noise.at(seed + 44, c.x, c.z, 8) > 0.05) {
				c.set(top, p.sand());
			}
			return;
		}
		int u = Math.floorMod((int) Math.floor(dx), 46), v = (int) (river - WATER - 13), plot = Math.floorDiv((int) Math.floor(dx), 46) * 2 + (dz > RIVER ? 1 : 0);
		if (u < 3) {
			// A bank between two people's land, with the way down to the water on it.
			c.set(top, u == 1 ? silt : grass);
			return;
		}
		if ((u - 3) % 9 == 4) {
			c.set(top, water);
			c.set(top - 1, silt);
			return;
		}
		int kind = (int) (5 * Noise.unit(Noise.hash(seed, plot, v / 20, 45)));
		if (v % 20 == 0 || kind == 4) {
			return;
		}
		c.set(top, soil);
		double r = Noise.unit(Noise.hash(seed, c.x, c.z, 46));
		c.set(top + 1, switch (kind) {
			case 0, 1 -> b("wheat[age=" + (r < 0.6 ? 7 : r < 0.9 ? 6 : 5) + "]");
			case 2 -> r < 0.8 ? b("cornflower") : green;
			default -> r < 0.9 ? b("beetroots[age=" + (r < 0.5 ? 3 : 2) + "]") : Blocks.AIR.defaultBlockState();
		});
		if (kind == 2) {
			// Flax in flower.
			c.set(top, grass);
		}
	}

	/** The quay where the road ends, with a barge at it that still has a granite beam on board. {@code out} is blocks past the edge of the river. */
	private boolean quay(Column c, int top, int dx, int out) {
		if (out <= 1 && out > -9 && Math.abs(dx) <= 22) {
			boolean rim = out == 1 || Math.abs(dx) == 22, steps = dx >= -19 && dx <= -17 && out > -4;
			c.fill(Math.min(top, BASE - 9), BASE - 1, p.core());
			int down = steps ? Math.min(DEEP + 1, out + 4) : 0;
			c.fill(BASE - down + 1, BASE, Blocks.AIR.defaultBlockState());
			c.set(BASE - down, rim && !steps ? p.casing() : Math.floorMod(dx, 5) == 0 || Math.floorMod(out, 4) == 0 ? p.chalk() : p.core());
			if (out == 0 && !steps && Math.floorMod(dx, 11) == 5) {
				c.fill(BASE + 1, BASE + 2, pole);
			} else if (out == -7 && Math.abs(dx) > 7 && Math.floorMod(dx * 7, 5) < 2) {
				c.set(BASE + 1, Math.floorMod(dx, 3) == 0 ? b("composter") : b("decorated_pot"));
			}
			return true;
		}
		double u = (dx - 5.5) / 15.5, v = out - 6;
		double half = 3.7 * (1 - Math.pow(Math.abs(u), 3.4));
		if (Math.abs(u) > 1 || Math.abs(v) > half) {
			return false;
		}
		c.fill(top - 2, top, mud);
		c.fill(top + 1, BASE - DEEP, water);
		int deck = BASE - DEEP + 1 + (int) Math.round(3.2 * Math.pow(Math.abs(u), 4));
		boolean side = Math.abs(v) > half - 1 || Math.abs(u) > 0.93;
		c.fill(BASE - DEEP - 1, deck - 1, b("spruce_planks"));
		c.set(deck, side ? b("spruce_planks") : b("oak_planks"));
		if (side) {
			c.set(deck + 1, b("spruce_slab"));
		} else if (dx == 0 && out == 6) {
			c.fill(deck + 1, deck + 11, pole);
		} else if (dx >= 3 && dx <= 14 && Math.abs(v) <= 1) {
			c.set(deck + 1, dx == 5 || dx == 12 ? b("stripped_oak_log[axis=z]") : Blocks.AIR.defaultBlockState());
			c.fill(deck + 2, deck + 3, b(out == 6 ? "granite" : "polished_granite"));
		} else if (dx == -4 && Math.abs(v) == 1) {
			c.set(deck + 1, b("barrel[facing=up]"));
		}
		if (dx == 0 && Math.abs(v) <= 3) {
			// The sail, rolled up on its yard.
			c.set(deck + 9, b("stripped_oak_log[axis=z]"));
			c.set(deck + 8, b("white_wool"));
		}
		return true;
	}

	// what grows

	@Override
	public void dress(Dresser d) {
		gallows(d);
		d.scatter(1.1, DESERT, (px, py, pz) -> litter(d, px, py, pz));
		d.scatter(0.8, CLIFFS, (px, py, pz) -> litter(d, px, py, pz));
		d.scatter(2.6, STRIP, (px, py, pz) -> bank(d, px, py, pz));
		d.scatter(0.55, STRIP, (px, py, pz) -> palm(d, px, py, pz));
		d.scatter(0.12, STRIP, (px, py, pz) -> sweep(d, px, py, pz));
		d.scatter(0.05, DESERT, (px, py, pz) -> {
			if (d.get(px, py - 1, pz).is(p.sand().getBlock())) {
				d.tree(px, py, pz, d.range(2, 3), d.range(1.8, 2.6), bark, leaves);
			}
		});
	}

	/** What there is on sand: a tuft, a dry bush, a flat stone. */
	private void litter(Dresser d, int px, int py, int pz) {
		int kind = d.random.nextInt(5);
		for (int i = 0; i < 4; i++) {
			int tx = px + d.range(-4, 4), tz = pz + d.range(-4, 4);
			if (!d.reaches(tx, tz)) {
				continue;
			}
			int ty = d.top(tx, tz);
			BlockState under = d.get(tx, ty - 1, tz);
			if (under.is(p.sand().getBlock()) || under.is(p.chalk().getBlock())) {
				d.soft(tx, ty, tz, kind == 0 ? stone : kind < 3 ? tuft : dead);
			}
		}
	}

	private void bank(Dresser d, int px, int py, int pz) {
		double river = river(px, pz);
		if (river > WATER - 3 && river < WATER + 3) {
			for (int i = 0; i < 9; i++) {
				int tx = px + d.range(-3, 3), tz = pz + d.range(-2, 2);
				if (d.reaches(tx, tz) && river(tx, tz) >= WATER && river(tx, tz) < WATER + 3) {
					int ty = d.top(tx, tz);
					if (d.get(tx, ty - 1, tz).is(mud.getBlock()) && d.get(tx, ty, tz).isAir()) {
						d.post(tx, ty, tz, d.range(2, 4), reed);
					}
				}
			}
			return;
		}
		for (int i = 0; i < 6; i++) {
			int tx = px + d.range(-4, 4), tz = pz + d.range(-4, 4);
			if (d.reaches(tx, tz)) {
				int ty = d.top(tx, tz);
				if (d.get(tx, ty - 1, tz).is(grass.getBlock()) && d.get(tx, ty, tz).isAir()) {
					d.soft(tx, ty, tz, d.random.nextInt(8) == 0 ? tall : green);
				}
			}
		}
	}

	/** A date palm: a leaning trunk and a crown of long leaves that hang at the ends. */
	private void palm(Dresser d, int px, int py, int pz) {
		if (!d.get(px, py - 1, pz).is(grass.getBlock()) || Math.abs(px - x) < 9 || river(px, pz) < WATER + 5) {
			return;
		}
		int high = d.range(7, 12);
		double leanX = d.range(-0.16, 0.16), leanZ = d.range(-0.16, 0.16);
		int tx = px, ty = py, tz = pz;
		for (int i = 0; i < high; i++) {
			tx = px + (int) Math.round(leanX * i * i / high);
			tz = pz + (int) Math.round(leanZ * i * i / high);
			ty = py + i;
			d.set(tx, ty, tz, trunk);
		}
		for (int i = 0; i < 8; i++) {
			double angle = i * Math.PI / 4 + 0.2, far = i % 2 == 0 ? 4.6 : 3.6;
			for (double t = 0; t <= far; t += 0.5) {
				int fx = tx + (int) Math.round(Math.cos(angle) * t), fz = tz + (int) Math.round(Math.sin(angle) * t), fy = ty + 1 + (t < 1.5 ? 0 : t < 3 ? i % 2 == 0 ? 1 : 0 : t < 4.2 ? 0 : -1);
				if (d.reaches(fx, fz)) {
					d.soft(fx, fy, fz, frond);
				}
			}
		}
		d.soft(tx, ty + 1, tz, frond);
	}

	/** A pole on a post with a pot at one end and a lump of mud at the other, for lifting the river into a field. */
	private void sweep(Dresser d, int px, int py, int pz) {
		double river = river(px, pz);
		if (river < WATER + 8 || river > WATER + 12 || Math.abs(px - x) < 12) {
			return;
		}
		d.post(px, py, pz, 4, pole);
		int way = pz - z > RIVER ? -1 : 1;
		for (int i = -4; i <= 5; i++) {
			if (d.reaches(px, pz + i * way)) {
				d.soft(px, py + 4 + (i < -1 ? 1 : 0), pz + i * way, i == -4 ? p.brick() : beam);
			}
		}
		if (d.reaches(px, pz + 5 * way)) {
			d.soft(px, py + 3, pz + 5 * way, Blk.of("oak_fence"));
			d.soft(px, py + 2, pz + 5 * way, Blk.of("oak_fence"));
			d.soft(px, py + 1, pz + 5 * way, Blk.of("decorated_pot"));
		}
	}
}
