package com.civilcraft.world.copies.piece;

import com.civilcraft.world.copies.Archers;
import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.land.Column;
import com.civilcraft.world.copies.land.Noise;
import com.civilcraft.world.structure.StructureSpec;
import java.util.ArrayList;
import java.util.List;
import java.util.function.Consumer;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import org.jspecify.annotations.Nullable;

/**
 * The first pit of E11, The Terracotta Army: 3,000 long, 400 wide and 24 deep, with eleven corridors of kneeling archers between walls
 * of rammed earth. People step out on the middle of its south rim, and the whole army kneels facing them. The first fourteen ranks
 * kneel on a slope that goes down as slowly as the eye does, so the first faces are level with the ground and none hides the one behind.
 *
 * <p>Everything is counted from the pit's south west corner: {@code u} blocks north of its south edge, {@code v} blocks east of its west
 * edge and {@code h} blocks over its floor. Nothing here moves. The heads that turn are {@link Heads}.
 */
public final class ClayArmy {
	public static final int LENGTH = 3000;
	public static final int WIDTH = 400;
	public static final int DEPTH = 24;
	public static final int CORRIDORS = 11;
	/** A corridor is {@link #LANE} wide and holds {@link #FILES} files, {@link #STEP} apart both ways. A wall stands on its west side. */
	public static final int LANE = 32;
	public static final int WALL = 4;
	public static final int PERIOD = LANE + WALL;
	public static final int FILES = 4;
	public static final int STEP = 8;
	/** How high the walls between the corridors are and how high the ledge is that runs round the sides of the pit. */
	public static final int RIDGE = 10;
	public static final int LEDGE = 12;
	/** Where the first bay begins, how long a bay is and how often a lane crosses the whole pit. */
	public static final int FRONT = 152;
	public static final int BAY = 120;
	public static final int CROSSING = 480;
	public static final int BAYS = (LENGTH - 56 - FRONT) / BAY;
	/** Corridors beside the pit on the west that are still full of earth, with the ranks in them. */
	public static final int BURIED = 3;
	/** The lane people look down when they step out: the middle of the eighth corridor. */
	public static final int MIDDLE = WALL + 7 * PERIOD + LANE / 2;
	/** Where the small one stands on his square of felt, north of the pit's edge. */
	public static final int SUBJECT = 138;
	/** The ranks that kneel on the slope, and how high over the floor the first of them does. */
	public static final int SLOPE = 14;
	public static final int FIRST_STEP = 21;
	/** Half the lane down the slope, and half the way out of the far end. */
	private static final int AISLE = 2, GATE = 5;
	/** Between the way in and the pit's edge, and how much ground round the pit belongs to it. */
	private static final int SETBACK = 3, SOUTH = 32, NORTH = 88, EAST = 12, WEST = BURIED * PERIOD + 16;
	/** How long the way out of the far end is, under the plain, to where the other bookend stands. */
	public static final int PASSAGE = 7;
	/** Quarters clockwise from west: they face south, towards the way in. */
	public static final int FACING = 3;
	/** What the people who were sent here left standing in the lanes that cross the pit, {@link #PROP_WIDE} by {@link #PROP_DEEP} blocks each. */
	public static final String HEADS = "ranks_spare_heads", PAINT = "ranks_paint_stage", BEAMS = "ranks_beam_stack", MESS = "ranks_mess";
	public static final int PROP_WIDE = 14, PROP_DEEP = 8;

	/** What became of a bay of a corridor. */
	public enum Kind { OPEN, ROOFED, FALLEN, HALF, WET, EMPTY }

	/** What is where a figure should be: nobody, a whole one, one whose head lies beside him, or only his felt. */
	public enum Figure { NONE, WHOLE, HEADLESS, FELT }

	private static final Kind[] FIRST = {Kind.OPEN, Kind.ROOFED, Kind.HALF, Kind.OPEN, Kind.ROOFED, Kind.OPEN, Kind.OPEN, Kind.OPEN, Kind.OPEN, Kind.FALLEN, Kind.OPEN};

	/** The blocks of the copy the pits are dug in and paved with. {@code old} is the red brown soil that lies between two winds' worth of loess. */
	public record Palette(BlockState loess, BlockState old, BlockState rammed, BlockState slip, BlockState paving) {
	}

	/** One of the small things in a crossing lane: its drawing and the north west corner of it. It faces south like everybody else. */
	public record Prop(String spec, @Nullable StructureSpec drawing, int u, int v) {
		Prop(String spec, int u, int v) {
			this(spec, StructureSpec.load(spec), u, v);
		}
	}

	/** Anywhere figures kneel, as far as the turning of their heads is concerned. */
	public interface Kneeling {
		/** The heads of every figure within {@code range} blocks east or west and north or south of a column, dug out or not. */
		void heads(int x, int z, int range, Consumer<BlockPos> into);

		/** Whether the head at a place belongs to one of these that never turns. False for anybody else's. */
		boolean stillAt(int x, int z);
	}

	/** The earth of the country at a depth under the plain: yellow, with a band of old red soil every tenth block. */
	public static BlockState soil(long seed, int x, int z, int down, Palette p) {
		int band = Math.floorMod(down + (int) Math.round(Noise.at(seed + 31, x, z, 70) * 3), 10);
		return band == 5 || band == 6 ? p.old : p.loess;
	}

	/**
	 * The part of a figure in a column {@code dx, dz} from his middle, with the felt under him two blocks out to every side.
	 * {@code stands} is the height of his lowest layer.
	 */
	static void kneel(Column c, int dx, int dz, int stands, int quarter, boolean headless, BlockState felt) {
		for (int layer = 0; layer < Archers.HEIGHT; layer++) {
			BlockState cell = Archers.cell(dx, layer, dz, quarter);
			if (cell != null && !(headless && layer == Archers.HEAD_LAYER)) {
				c.set(stands + layer, cell);
			} else if (layer == 0 && c.get(stands).isAir() && c.solid(stands - 1)) {
				c.set(stands, felt);
			}
		}
	}

	/** A small thing drawn as a structure, laid into a column of a pit. {@code ix, iz} count from its corner once it is turned. */
	static void inset(Column c, @Nullable StructureSpec spec, int ix, int iz, int floor, int turn) {
		if (spec == null) {
			return;
		}
		int q = Math.floorMod(turn, 4), wide = q % 2 == 0 ? spec.sizeX() : spec.sizeZ(), deep = q % 2 == 0 ? spec.sizeZ() : spec.sizeX();
		if (ix < 0 || iz < 0 || ix >= wide || iz >= deep) {
			return;
		}
		int sx = switch (q) {
			case 1 -> iz;
			case 2 -> spec.sizeX() - 1 - ix;
			case 3 -> spec.sizeX() - 1 - iz;
			default -> ix;
		};
		int sz = switch (q) {
			case 1 -> spec.sizeZ() - 1 - ix;
			case 2 -> spec.sizeZ() - 1 - iz;
			case 3 -> ix;
			default -> iz;
		};
		for (int sy = 0; sy < spec.sizeY(); sy++) {
			BlockState state = spec.state(sx, sy, sz);
			if (!state.isAir()) {
				c.set(floor + sy, q == 0 ? state : state.rotate(Rotation.values()[q]));
			}
		}
	}

	private ClayArmy() {
	}

	/** The pit in front of a way in at {@code x, z}, in ground at {@code base}. */
	public static SetPiece pit(Pit pit) {
		int x = pit.west + WIDTH / 2, z = pit.south - LENGTH / 2;
		int fromX = pit.west - WEST, toX = pit.west + WIDTH - 1 + EAST, fromZ = pit.south - LENGTH + 1 - NORTH, toZ = pit.south + SOUTH;
		int sizeX = toX - fromX + 1, sizeZ = toZ - fromZ + 1;
		BlockPos small = pit.at(SUBJECT - 4, MIDDLE, 1), way = pit.at(-SETBACK, MIDDLE, DEPTH + 1), far = pit.at(LENGTH - 20, MIDDLE, 1);
		return SetPiece.at("The First Pit", x, z, pit.base).apron(28)
			.add(new Rect(fromX + sizeX / 2, fromZ + sizeZ / 2, sizeX - 1 + sizeX % 2, sizeZ - 1 + sizeZ % 2).reaches(DEPTH + 5, 30).section(pit::lay))
			.zone("subject", small.getX() - x, small.getY() - pit.base, small.getZ() - z)
			.zone("arrival", way.getX() - x, way.getY() - pit.base, way.getZ() - z)
			.zone("far", far.getX() - x, far.getY() - pit.base, far.getZ() - z)
			.build();
	}

	/** How high over the floor a rank kneels: down the slope a block or two at a time, then on the floor. */
	public static int step(int rank) {
		return rank >= SLOPE ? 0 : (int) Math.round(FIRST_STEP * (1 - rank / (double) SLOPE));
	}

	/** How high the slope is at a row. The last row of a step that is two high is half way, so nobody has to climb. */
	static int slope(int u) {
		int rank = Math.floorDiv(u, STEP), high = step(rank);
		return Math.floorMod(u, STEP) == STEP - 1 && high - step(rank + 1) > 1 ? high - 1 : high;
	}

	/** The nearest crossing lane's middle to a place along the pit, the last of them the open end of it. */
	private static int crossing(int u) {
		return FRONT + CROSSING * Math.clamp(Math.round((u - FRONT) / (double) CROSSING), 1, (LENGTH - FRONT) / CROSSING);
	}

	public static final class Pit implements Kneeling {
		public final long seed;
		public final int west, south, base, floor;
		private final Palette p;
		private final List<Prop> props = new ArrayList<>();
		private final BlockState air = Blocks.AIR.defaultBlockState(), felt = Blk.of("green_carpet"), lip = Blk.of("stripped_spruce_log[axis=x]"), mud = Blk.of("packed_mud"), lantern = Blk.of("lantern"),
			hanging = Blk.of("lantern[hanging=true]"), post = Blk.of("dark_oak_log"), beamX = Blk.of("spruce_log[axis=x]"), oldBeamX = Blk.of("stripped_spruce_log[axis=x]"),
			beamZ = Blk.of("stripped_spruce_log[axis=z]"), girder = Blk.of("dark_oak_log[axis=z]"), planks = Blk.of("spruce_planks"), fence = Blk.of("spruce_fence"),
			brick = Blk.of("mud_bricks"), brickWall = Blk.of("mud_brick_wall"), water = Blk.of("water"), grass = Blk.of("short_dry_grass"),
			downNorth = Blk.of("mud_brick_stairs[facing=south]"), downSouth = Blk.of("mud_brick_stairs[facing=north]"), plankWest = Blk.of("spruce_stairs[facing=west]"),
			plankEast = Blk.of("spruce_stairs[facing=east]"), under = Blk.of("dark_oak_stairs[half=top,facing=west]"), underEast = Blk.of("dark_oak_stairs[half=top,facing=east]"),
			basket = Blk.of("composter"), barrel = Blk.of("barrel[facing=up]");

		/** For a way in at {@code x, z}: the pit's edge is three blocks north of it. */
		public Pit(long seed, int x, int z, int base, Palette palette) {
			this.seed = seed;
			this.west = x - MIDDLE;
			this.south = z - SETBACK;
			this.base = base;
			this.floor = base - DEPTH;
			this.p = palette;
			String[][] lanes = {{HEADS, MESS}, {BEAMS, PAINT}, {MESS, HEADS}, {PAINT, BEAMS}, {HEADS, PAINT}};
			for (int lane = 0; lane < lanes.length; lane++) {
				int u = FRONT + CROSSING * (lane + 1) + PROP_DEEP;
				// Either side of the middle, so whoever walks straight down the pit passes between them.
				props.add(new Prop(lanes[lane][0], u, WALL + 6 * PERIOD + 14 - lane % 2 * PERIOD));
				props.add(new Prop(lanes[lane][1], u, WALL + 8 * PERIOD + 4 + lane / 2 % 2 * PERIOD));
			}
		}

		public List<Prop> props() {
			return props;
		}

		/** The part of a prop in a column of a crossing lane. */
		private void prop(Column c, int u, int v) {
			for (Prop prop : props) {
				if (u <= prop.u && u > prop.u - PROP_DEEP && v >= prop.v && v < prop.v + PROP_WIDE) {
					inset(c, prop.drawing, v - prop.v, prop.u - u, floor, 0);
				}
			}
		}

		/** A place in the pit as a block of the world. */
		public BlockPos at(int u, int v, int h) {
			return new BlockPos(west + v, floor + h, south - u);
		}

		private double roll(long a, long b, int salt) {
			return Noise.unit(Noise.hash(seed, a, b, salt));
		}

		// what stands where

		/** What became of a bay. The first ones are the same in every world, because they are what people see when they step out. */
		public Kind kind(int corridor, int bay) {
			if (corridor < 0 || corridor >= CORRIDORS || bay < 0 || bay >= BAYS) {
				return Kind.OPEN;
			}
			if (bay == 0) {
				return FIRST[corridor];
			}
			double roll = roll(corridor, bay, 11);
			return roll < 0.40 ? Kind.OPEN : roll < 0.64 ? Kind.ROOFED : roll < 0.74 ? Kind.FALLEN : roll < 0.88 ? Kind.HALF : roll < 0.96 ? Kind.WET
				: bay > 3 ? Kind.EMPTY : Kind.OPEN;
		}

		/** The kind of ground at a place in a corridor, which is open where a lane crosses. */
		Kind kindAt(int corridor, int u) {
			return inside(u) < 0 ? Kind.OPEN : kind(corridor, Math.floorDiv(u - FRONT, BAY));
		}

		/** How many blocks a place is inside its bay, clear of the lane at the end of it. Less than nought in the lane. */
		static int inside(int u) {
			if (u < FRONT || u >= FRONT + BAYS * BAY) {
				return -1;
			}
			int in = Math.floorMod(u - FRONT, BAY), end = Math.min(in, BAY - 1 - in);
			return Math.min(end - 3, Math.abs(u - crossing(u)) - 10);
		}

		/** Who kneels in a file of a corridor, {@code rank} ranks from the front. Corridors below nought are the ones nobody has dug. */
		public Figure figure(int corridor, int file, int rank) {
			int u = rank * STEP + STEP / 2, v = WALL + corridor * PERIOD + file * STEP + STEP / 2;
			if (rank < 0 || u >= LENGTH - 64 || corridor < -BURIED || corridor >= CORRIDORS || u > FRONT && Math.abs(u - crossing(u)) < 10) {
				return Figure.NONE;
			}
			if (corridor < 0) {
				return rank < SLOPE + 4 ? Figure.NONE : Figure.WHOLE;
			}
			if (Math.abs(v - MIDDLE) <= 10 && Math.abs(u - SUBJECT) <= 12) {
				return Figure.NONE;
			}
			Kind kind = kindAt(corridor, u);
			if (kind == Kind.EMPTY) {
				return Figure.FELT;
			}
			return kind == Kind.FALLEN && roll(v, u, 12) < 0.18 && !still(u, v) ? Figure.HEADLESS : Figure.WHOLE;
		}

		/** One in a few hundred never turns his head. He is the one with something in him. */
		public boolean still(int u, int v) {
			return u > FRONT && roll(v, u, 13) < 1 / 260.0;
		}

		/** The place along and across the pit a column of the world is. */
		public int u(int z) {
			return south - z;
		}

		public int v(int x) {
			return x - west;
		}

		/** A head that has come off lies on the floor in front of its figure and looks just the same. */
		@Override
		public void heads(int x, int z, int range, Consumer<BlockPos> into) {
			int u = u(z), v = v(x);
			int firstRank = Math.max(0, Math.ceilDiv(u - range - STEP / 2, STEP)), lastRank = Math.min(LENGTH / STEP, Math.floorDiv(u + range - STEP / 2, STEP));
			int firstCorridor = Math.max(-BURIED, Math.floorDiv(v - range, PERIOD)), lastCorridor = Math.min(CORRIDORS - 1, Math.floorDiv(v + range, PERIOD));
			for (int corridor = firstCorridor; corridor <= lastCorridor; corridor++) {
				for (int file = 0; file < FILES; file++) {
					int across = WALL + corridor * PERIOD + file * STEP + STEP / 2;
					if (Math.abs(across - v) > range) {
						continue;
					}
					for (int rank = firstRank; rank <= lastRank; rank++) {
						Figure figure = figure(corridor, file, rank);
						int along = rank * STEP + STEP / 2;
						if (figure == Figure.WHOLE) {
							into.accept(at(along, across, step(rank) + 1 + Archers.HEAD_LAYER));
						} else if (figure == Figure.HEADLESS) {
							into.accept(at(along - STEP / 2, across + 1, 1));
						}
					}
				}
			}
			for (Prop prop : props) {
				if (Math.abs(prop.u - u) > range + PROP_DEEP || Math.abs(prop.v - v) > range + PROP_WIDE) {
					continue;
				}
				for (int[] at : SiteHeads.in(prop.drawing)) {
					if (Math.abs(prop.u - at[2] - u) <= range && Math.abs(prop.v + at[0] - v) <= range) {
						into.accept(at(prop.u - at[2], prop.v + at[0], at[1]));
					}
				}
			}
		}

		@Override
		public boolean stillAt(int x, int z) {
			// The heads on the floor lie out of line and have nothing in them.
			int u = u(z), v = v(x);
			return u < LENGTH && v < WIDTH && Math.floorMod(v - WALL - STEP / 2, STEP) == 0 && still(u, v);
		}

		// the ground

		/** How high the ground of the pit stands over its floor at a place in it. */
		int top(int u, int v) {
			if (u < 0 || v < 0 || v >= WIDTH || u >= LENGTH) {
				return DEPTH;
			}
			int edge = Math.min(Math.min(v, WIDTH - 1 - v), LENGTH - 1 - u), side = Math.min(v, WIDTH - 1 - v);
			if (u < SLOPE * STEP) {
				return Math.max(Math.abs(v - MIDDLE) <= AISLE ? DEPTH - u : side < WALL ? LEDGE : 0, slope(u));
			}
			if (edge < WALL) {
				if (u >= LENGTH - WALL && Math.abs(v - MIDDLE) <= GATE) {
					return 0;
				}
				int down = down(u, side);
				return down < 0 ? LEDGE : Math.max(0, LEDGE - down);
			}
			if (Math.floorMod(v, PERIOD) < WALL) {
				return ridge(u);
			}
			return 0;
		}

		/** How many treads down the stair from a ledge to the lanes a place is. The first is let into the ledge. Anywhere beside it is -1. */
		private static int down(int u, int side) {
			int down = u - sideStair(u) - 15;
			return side >= 2 && side < WALL && down >= 0 && down < 14 ? down : -1;
		}

		/** A wall between two corridors: steps up from the lane at each end, and gone where a lane crosses. */
		static int ridge(int u) {
			if (u < FRONT + 2 || u >= LENGTH - 56) {
				return 0;
			}
			int from = Math.min(u - FRONT - 2, Math.abs(u - crossing(u)) - 6);
			return Math.clamp(from + 1, 0, RIDGE);
		}

		/** Whether an arch goes through the walls here, and how far from the middle of it: 9 or more is solid wall. */
		static int arch(int u) {
			int near = Math.floorMod(u - FRONT + BAY / 2, BAY) - BAY / 2;
			return ridge(u) == RIDGE ? Math.abs(near) : 9;
		}

		/** Where the stair in the side of the pit nearest before a place begins. There is one every two bays. */
		static int sideStair(int u) {
			return FRONT + 86 + Math.floorDiv(u - FRONT - 86, 2 * BAY) * 2 * BAY;
		}

		/** The earth, with the foot of the pit's sides beaten hard. */
		BlockState soil(int x, int y, int z) {
			return y < floor + 3 ? p.rammed : ClayArmy.soil(seed, x, z, base - y, p);
		}

		void lay(Column c, At at) {
			int u = u(c.z), v = v(c.x);
			for (int y = floor - 3; y < base; y++) {
				c.set(y, soil(c.x, y, c.z));
			}
			if (u < 0 || u >= LENGTH || v < 0 || v >= WIDTH) {
				outside(c, u, v);
				return;
			}
			int top = top(u, v);
			c.fill(floor + top + 1, base + 1, air);
			int side = Math.min(v, WIDTH - 1 - v), corridor = Math.floorDiv(v, PERIOD), across = Math.floorMod(v, PERIOD) - WALL;
			if (u < SLOPE * STEP) {
				incline(c, u, v, top);
			} else if (side < WALL || u >= LENGTH - WALL) {
				ledge(c, u, v, side, top);
			} else if (across < 0) {
				wall(c, u, v, across + WALL, top);
			} else {
				corridor(c, u, v, corridor, across);
			}
			if (u < FRONT) {
				square(c, u, v);
			} else if (Math.abs(u - crossing(u)) < 10) {
				prop(c, u, v);
			}
			kneel(c, u, v, corridor, across);
		}

		// the slope and the small one

		private void incline(Column c, int u, int v, int top) {
			int in = Math.floorMod(u, STEP), off = Math.abs(v - MIDDLE);
			boolean down = top(u + 1, v) < top;
			if (off <= AISLE) {
				c.set(floor + top, down ? downNorth : brick);
				if (off == AISLE && in == 0 && u % 16 == (v > MIDDLE ? 8 : 0) && u > 0) {
					c.set(floor + top + 1, brickWall);
					c.set(floor + top + 2, lantern);
				}
				return;
			}
			// Each step is faced with a beam along its lip, on posts.
			c.set(floor + top, down ? lip : in >= 2 && in <= 6 ? p.paving : p.rammed);
			if (u == 0) {
				c.fill(floor + top, base - 1, Math.floorMod(v, 8) == 0 ? post : p.rammed);
				c.set(base - 1, lip);
			}
		}

		/** The square kept clear at the foot of the slope, and the one all the others were copied from. */
		private void square(Column c, int u, int v) {
			int off = Math.abs(v - MIDDLE), along = Math.abs(u - SUBJECT);
			if (off > 9 || along > 10) {
				return;
			}
			c.set(floor, off == 9 || along == 10 ? brick : (v + u & 1) == 0 ? p.paving : p.rammed);
			if (Math.max(off, along) <= 2) {
				c.set(floor + 1, off + along == 0 ? Archers.bookend(FACING) : felt);
			} else if (off == 6 && along == 6) {
				c.set(floor + 1, brickWall);
				c.set(floor + 2, lantern);
			} else if (off == 4 && u == SUBJECT - 4) {
				c.set(floor + 1, v < MIDDLE ? Blk.of("lectern[facing=south]") : barrel);
			}
		}

		// the sides and the walls

		private void ledge(Column c, int u, int v, int side, int top) {
			boolean end = u >= LENGTH - WALL && side >= WALL;
			int in = end ? LENGTH - 1 - u : side;
			if (end && Math.abs(v - MIDDLE) <= GATE + 1) {
				gateway(c, v, in);
				return;
			}
			if (top < LEDGE || down(u, side) == 0) {
				c.set(floor + top, top > 0 ? downNorth : p.paving);
				return;
			}
			c.set(floor + LEDGE, in == 3 ? (end ? beamX : beamZ) : in == 1 || in == 2 ? Math.floorMod(end ? v : u, 5) == 0 ? p.rammed : planks : p.rammed);
			boolean stairBelow = !end && u - sideStair(u) >= 12 && u - sideStair(u) < 30;
			if (in == 3) {
				int along = end ? v : u;
				if (Math.floorMod(along, 8) == 0) {
					c.fill(floor + 1, floor + LEDGE - 1, post);
				}
				if (Math.floorMod(along, 32) == 16) {
					c.set(floor + 4, lantern);
					c.set(floor + 5, air);
				}
				if (!stairBelow && !onBridge(u) && (end || u < LENGTH - WALL)) {
					c.set(floor + LEDGE + 1, fence);
				}
			}
			if (in == 0 && Math.floorMod(end ? v : u, 48) == 24) {
				c.set(floor + LEDGE + 1, brickWall);
				c.set(floor + LEDGE + 2, lantern);
			}
		}

		/** The way out of the north end, to where the other one stands. */
		private void gateway(Column c, int v, int in) {
			int off = Math.abs(v - MIDDLE);
			if (off == GATE + 1) {
				c.fill(floor + 1, floor + 11, post);
				c.set(floor + LEDGE, planks);
				return;
			}
			c.set(floor, p.paving);
			c.set(floor + 10, off == GATE ? in == 0 || in == 3 ? post : air : off % 2 == 1 && in == 1 ? hanging : air);
			c.fill(floor + 11, floor + 11, beamX);
			c.set(floor + LEDGE, planks);
			if (in == 3) {
				c.set(floor + LEDGE + 1, fence);
			}
		}

		private void wall(Column c, int u, int v, int in, int top) {
			int corridor = Math.floorDiv(v, PERIOD), arch = arch(u);
			if (top <= 0) {
				paving(c, u, v);
				return;
			}
			c.fill(floor + 1, floor + top, p.rammed);
			boolean fromSouth = top(u - 1, v) == top - 1, tread = fromSouth || top(u + 1, v) == top - 1, face = in == 0 || in == 3;
			if (tread) {
				c.set(floor + top, fromSouth ? downSouth : downNorth);
				if (face) {
					c.fill(floor + 1, floor + top - 1, brick);
				}
				if (top < RIDGE) {
					return;
				}
			} else if (face) {
				c.set(floor + RIDGE, roll(Math.floorDiv(u, 9), v, 22) < 0.86 ? beamZ : p.rammed);
				if (Math.floorMod(u, 8) == 0 && arch > 4) {
					c.fill(floor + 1, floor + RIDGE - 1, post);
				}
				if (Math.floorMod(u, 32) == 20 && arch > 4) {
					c.set(floor + 4, lantern);
					c.set(floor + 5, air);
				}
			} else if (roll(Math.floorDiv(u, 3), corridor, 23) < 0.35) {
				c.set(floor + RIDGE, planks);
			} else {
				c.set(floor + RIDGE, mud);
			}
			if (arch <= 2) {
				c.fill(floor + 1, floor + (arch == 2 ? 5 : 6), air);
				c.set(floor, p.paving);
				c.set(floor + 7, girder);
				if (arch == 0 && in == 1) {
					c.set(floor + 6, hanging);
				}
			} else if (arch == 3) {
				c.fill(floor + 1, floor + 6, face ? post : brick);
				c.set(floor + 7, girder);
			}
			// The ends of the beams of a roof lie on the edge of the wall and leave the middle of it to walk on.
			if (face) {
				int neighbour = in == 0 ? corridor - 1 : corridor;
				Kind kind = kindAt(neighbour, u);
				if ((kind == Kind.ROOFED || kind == Kind.FALLEN) && beam(neighbour, u, kind) == 1) {
					c.set(floor + RIDGE + 1, timber(neighbour, u));
				} else if (Math.floorMod(u, 48) == 36 && !onBridge(u) && !tread) {
					c.set(floor + RIDGE + 1, fence);
					c.set(floor + RIDGE + 2, lantern);
				}
			}
			// One wall has a run of felt laid along it. It is a long way to the other end.
			if (corridor == 8 && !face && !tread) {
				c.set(floor + RIDGE + 1, felt);
			}
		}

		/** Whether a plank bridge crosses the corridors here, half way between two lanes. */
		static boolean onBridge(int u) {
			return u > FRONT && u < LENGTH - 60 && Math.abs(Math.floorMod(u - FRONT, CROSSING) - CROSSING / 2) <= 2;
		}

		// the corridors

		private void paving(Column c, int u, int v) {
			c.set(floor, Noise.at(seed + 32, c.x, c.z, 14) + roll(u, v, 24) * 0.3 > 0.42 ? p.loess : roll(u, v, 25) < 0.06 ? brick : p.paving);
		}

		/** Whether a whole beam (1), one fallen from the west (2) or the east (3) or nothing (0) lies over a row of a covered corridor. */
		private int beam(int corridor, int u, Kind kind) {
			int row = Math.floorMod(u, STEP);
			if (kind == Kind.ROOFED) {
				// Two rows are left open in front of every face, so the light falls on them.
				return row == 1 || row == 2 ? 0 : 1;
			}
			double roll = roll(corridor, u, 26);
			if (row == 7 || row == 0) {
				return roll < 0.3 ? 2 : roll < 0.6 ? 3 : 0;
			}
			return row >= 3 && row <= 5 && roll < 0.3 ? 1 : 0;
		}

		private BlockState timber(int corridor, int u) {
			return roll(corridor, u, 27) < 0.55 ? beamX : oldBeamX;
		}

		private void corridor(Column c, int u, int v, int corridor, int across) {
			Kind kind = kindAt(corridor, u);
			int mid = Math.abs(across - LANE / 2);
			paving(c, u, v);
			switch (kind) {
				case ROOFED, FALLEN -> roof(c, u, v, corridor, across, mid, kind);
				case HALF -> {
					int high = half(u, v, across);
					if (high > 0) {
						c.fill(floor, floor + high - 1, p.loess);
						c.set(floor + high, ClayArmy.soil(seed, c.x, c.z, DEPTH - high, p));
						if (Math.floorMod(u, STEP) == 0 && mid > 8 && roll(u, v, 29) < 0.05) {
							c.set(floor + high + 1, roll(v, u, 30) < 0.5 ? basket : barrel);
						}
					} else if (mid <= 1) {
						c.set(floor, planks);
					}
				}
				case WET -> {
					boolean pad = Math.abs(Math.floorMod(across, STEP) - 4) <= 1 && Math.abs(Math.floorMod(u, STEP) - 4) <= 1;
					if (mid <= 1) {
						c.set(floor, planks);
					} else if (!pad && across > 0 && across < LANE - 1 && inside(u) > 0) {
						c.set(floor - 1, p.slip);
						c.set(floor, water);
					}
				}
				default -> {
				}
			}
			if (onBridge(u) && kind != Kind.ROOFED && kind != Kind.HALF && u < LENGTH - 60) {
				bridge(c, u, corridor, across);
			}
		}

		/** How high the earth still lies in a corridor that is half dug: a trench down the middle and banks up to their shoulders. */
		int half(int u, int v, int across) {
			int mid = Math.abs(across - LANE / 2);
			int bank = mid <= 2 ? 0 : Math.min(mid - 2, 4 + (int) Math.round(1 + Noise.at(seed + 33, u, v, 11) * 1.4));
			return Math.max(0, Math.min(bank, inside(u)));
		}

		private void roof(Column c, int u, int v, int corridor, int across, int mid, Kind kind) {
			boolean whole = kind == Kind.ROOFED;
			int beam = beam(corridor, u, kind);
			if (across == LANE / 2) {
				boolean stands = whole || roll(corridor, Math.floorDiv(u, 16), 34) < 0.6;
				if (Math.floorMod(u, 16) == 8 && (whole || roll(corridor, Math.floorDiv(u, 16), 35) < 0.8)) {
					c.fill(floor + 1, floor + (stands ? RIDGE - 1 : 3 + (int) (roll(u, corridor, 36) * 4)), post);
				}
				if (stands) {
					c.set(floor + RIDGE, girder);
					if (Math.floorMod(u, 16) == 0) {
						c.set(floor + RIDGE - 1, hanging);
					}
				}
			} else if (mid == 1 && whole && Math.floorMod(u, 16) == 8) {
				c.set(floor + RIDGE, across < LANE / 2 ? underEast : under);
			}
			if (beam == 1) {
				c.set(floor + RIDGE + 1, timber(corridor, u));
				// Earth lies on the roof still, but not at the edge of a gap, or somebody who stepped down on the girder could not step up again.
				if (whole && Math.floorMod(u, STEP) >= 4 && Noise.at(seed + 37, c.x, c.z, 17) > 0.05) {
					c.set(floor + RIDGE + 2, p.loess);
					if (roll(u, v, 39) < 0.12) {
						c.set(floor + RIDGE + 3, grass);
					}
				}
			} else if (beam == 2 && across < 15) {
				c.set(floor + RIDGE + 1 - (int) Math.round((across + 1) * (RIDGE + 0.4) / 15), timber(corridor, u));
			} else if (beam == 3 && across >= LANE - 15) {
				c.set(floor + RIDGE + 1 - (int) Math.round((LANE - across) * (RIDGE + 0.4) / 15), timber(corridor, u));
			}
		}

		/** Planks from wall to wall, and up two steps where the ledge is higher than the walls. */
		private void bridge(Column c, int u, int corridor, int across) {
			int out = Math.abs(Math.floorMod(u - FRONT, CROSSING) - CROSSING / 2);
			int up = corridor == 0 ? Math.max(0, 2 - across) : corridor == CORRIDORS - 1 ? Math.max(0, across - LANE + 3) : 0;
			BlockState step = up == 0 ? planks : corridor == 0 ? plankWest : plankEast;
			c.set(floor + RIDGE + up, out < 2 ? step : up > 0 ? planks : planks);
			if (out == 2) {
				c.set(floor + RIDGE + up + 1, fence);
				if (across == LANE / 2) {
					c.set(floor + RIDGE + up + 2, lantern);
				}
			} else if (up == 0) {
				c.set(floor + RIDGE - 1, beamX);
			}
		}

		// the ranks

		/** The figure, or the part of one, in a column, with the felt under him. */
		private void kneel(Column c, int u, int v, int corridor, int across) {
			if (across < 0) {
				return;
			}
			int file = Math.floorDiv(across, STEP), rank = Math.floorDiv(u, STEP);
			int dx = Math.floorMod(across, STEP) - STEP / 2, du = Math.floorMod(u, STEP) - STEP / 2;
			if (Math.abs(dx) > 2 || Math.abs(du) > 2) {
				if (du == -STEP / 2 && dx == 1 && figure(corridor, file, rank) == Figure.HEADLESS) {
					c.set(floor + 1, Archers.head((int) (roll(u, v, 40) * Archers.WAYS)));
				}
				return;
			}
			Figure figure = figure(corridor, file, rank);
			if (figure == Figure.NONE) {
				return;
			}
			if (figure == Figure.FELT) {
				if (c.get(floor + 1).isAir()) {
					c.set(floor + 1, felt);
				}
				return;
			}
			ClayArmy.kneel(c, dx, -du, floor + step(rank) + 1, FACING, figure == Figure.HEADLESS, felt);
		}

		// beside the pit

		private void outside(Column c, int u, int v) {
			int side = v < 0 ? -1 - v : v - WIDTH;
			if (v < 0 && u >= 0 && u < LENGTH) {
				buried(c, u, v);
			}
			if (u >= LENGTH && Math.abs(v - MIDDLE) <= GATE + 1) {
				passage(c, u, v);
				return;
			}
			if (u >= 1 && u < LENGTH - 60 && (v < 0 || v >= WIDTH) && side < 4) {
				int t = sideStair(u) < FRONT ? 99 : u - sideStair(u);
				if (side < 3 && t >= 0 && t < 15) {
					int high = Math.max(LEDGE, DEPTH - t);
					c.fill(floor + high + 1, base + 1, air);
					c.set(floor + high, t < 12 ? downNorth : p.rammed);
					return;
				}
				if (side == (t >= -1 && t < 16 ? 3 : 0)) {
					c.set(base + 1, fence);
					if (Math.floorMod(u, 40) == 0) {
						c.set(base + 2, lantern);
					}
				} else if (side == 3 && t < 0) {
					return;
				}
			}
		}

		/** The ranks nobody has dug out, in earth to the top. Here and there somebody dug a trench to see if they were there. */
		private void buried(Column c, int u, int v) {
			int corridor = Math.floorDiv(v, PERIOD), across = Math.floorMod(v, PERIOD) - WALL;
			if (corridor < -BURIED) {
				return;
			}
			c.set(floor, across < 0 ? p.rammed : p.paving);
			int trench = trench(u, corridor, across);
			if (trench <= DEPTH) {
				c.fill(floor + trench + 1, base + 1, air);
				c.set(floor + trench, u - trenchFrom(u) < DEPTH - 5 ? downNorth : ClayArmy.soil(seed, c.x, c.z, DEPTH - trench, p));
			}
			kneel(c, u, v, corridor, across);
			if (trench <= DEPTH && across == 16 && Math.floorMod(u, 16) == 8 && u - trenchFrom(u) > DEPTH) {
				c.set(floor + trench + 1, brickWall);
				c.set(floor + trench + 2, lantern);
			}
		}

		/** Where the trench nearest before a place begins. Every other one is in the second corridor out. */
		static int trenchFrom(int u) {
			return 300 + Math.floorDiv(u - 300, 2 * BAY) * 2 * BAY;
		}

		/** How high the ground is in a trench. Its stair begins level with the grass, and where there is no trench it is one more than that. */
		private static int trench(int u, int corridor, int across) {
			int from = trenchFrom(u), t = u - from, wanted = Math.floorMod(from, 4 * BAY) < 2 * BAY ? -1 : -2;
			if (from < 0 || u >= LENGTH - 120 || corridor != wanted || across < 9 || across > 23 || t >= 56) {
				return DEPTH + 1;
			}
			return Math.max(5, DEPTH - t);
		}

		/** The cut through the earth from the north end of the pit to where the other one stands. */
		private void passage(Column c, int u, int v) {
			int off = Math.abs(v - MIDDLE), far = u - LENGTH;
			if (far >= PASSAGE) {
				return;
			}
			if (off == GATE + 1) {
				c.fill(floor + 1, floor + 11, far % 3 == 0 ? post : p.rammed);
				return;
			}
			c.set(floor, p.paving);
			c.fill(floor + 1, floor + 10, air);
			c.set(floor + 11, beamX);
			if (off == GATE && far % 3 == 0) {
				c.set(floor + 10, post);
			}
		}
	}
}
