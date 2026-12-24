package com.civilcraft.world.copies.piece;

import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.Rigging;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;

/**
 * The two ends of the flight in F12. Ahead of the machine, where it would come down and never does, is a hole in the shape of a ring with
 * everything laid out round it for somebody to land. At the other end of the rail is the tower that pulled it off, and its weight has not
 * reached the ground either.
 */
final class FlightCamps {
	/** The ring in the sand: how wide its middle is, how wide all of it is and how deep. */
	static final double ISLAND = 2.3, RING = 4.6;
	static final int DEEP = 30;
	/** How far down the wind the tower stands past the end of the rail. */
	static final int TOWER = FlightLand.RAIL_TO - 14;

	private final FlightLand.Palette p;
	private final FlightLand land;
	private final BlockState ash = b("stripped_oak_log[axis=y]"), spar = b("stripped_spruce_log[axis=y]"), across = b("stripped_spruce_log[axis=z]"), along = b("stripped_spruce_log[axis=x]"), fence = b("oak_fence"), lamp = b("lantern"), hung = b("lantern[hanging=true]"),
		plank = b("spruce_planks"), barrel = b("barrel[facing=up]"), sheet = b("white_wool"), blanket = b("gray_wool"), red = b("red_wool");
	/** Boxes and stands for books, in the measure of the machine. */
	private final List<Machine.Store> stores = new ArrayList<>();
	private BlockPos landingBook, towerBook;

	FlightCamps(FlightLand land, FlightLand.Palette palette) {
		this.land = land;
		this.p = palette;
	}

	private static BlockState b(String id) {
		return Blk.of(id);
	}

	List<Machine.Store> stores() {
		return stores;
	}

	BlockPos landingBook() {
		return landingBook;
	}

	BlockPos towerBook() {
		return towerBook;
	}

	private SetPiece.Builder piece(String name, MachineBoard board, int c, int half, int low, int high, boolean ring) {
		board.turn(state -> state.rotate(Rotation.COUNTERCLOCKWISE_90));
		int x = land.x, z = land.z - c;
		return SetPiece.at(name, x, z, FlightLand.BASE).sheer().add(new Rect(x, z, 2 * half + 1, 2 * half + 1).reaches(low, high).section((column, at) -> {
			int dc = z - column.z, ds = column.x - x;
			land.rail(column);
			if (ring) {
				hole(column, dc, ds);
			}
			board.lay(column, dc, ds, FlightLand.BASE);
		}));
	}

	/** A shaft in the shape of a ring, as deep as the light goes, with the spot to land on standing in the middle of it. */
	private void hole(com.civilcraft.world.copies.land.Column c, int dc, int ds) {
		double far = Math.hypot(dc, ds);
		if (far > RING + 1.2) {
			return;
		}
		if (far > ISLAND && far <= RING) {
			c.fill(FlightLand.BASE - DEEP + 1, FlightLand.BASE, b("air"));
			c.set(FlightLand.BASE - DEEP, b("black_concrete"));
			return;
		}
		// Its walls are the same beds of old sand as everywhere, but they are laid in rings.
		for (int y = FlightLand.BASE - DEEP; y <= FlightLand.BASE; y++) {
			int bed = FlightLand.BASE - y;
			c.set(y, bed < 1 ? p.shaft() : bed % 7 == 3 ? p.black() : bed % 7 == 5 ? p.shaft() : p.pan());
		}
	}

	/** The landing: mats, lamps, a stretcher and a table with something to drink on it. */
	SetPiece landing() {
		int half = 24;
		MachineBoard board = new MachineBoard(-half, half, 0, 12, -half, half);
		// Mats all round the ring, two deep, for somebody to come down on.
		for (int i = 0; i < 16; i++) {
			double a = Math.PI * 2 * (i + 0.5) / 16;
			for (int row = 0; row < 2; row++) {
				double r = 8 + 3.4 * row;
				int c = (int) Math.round(r * Math.cos(a)), s = (int) Math.round(r * Math.sin(a));
				boolean wide = Math.abs(Math.cos(a)) > 0.7;
				for (int u = -1; u <= 1; u++) {
					for (int v = 0; v <= 1; v++) {
						int mc = c + (wide ? v : u), ms = s + (wide ? u : v);
						if (Math.hypot(mc, ms) > RING + 1.3) {
							board.set(mc, 1, ms, u == -1 ? sheet : (i + row) % 3 == 0 ? blanket : p.machine().covert());
						}
					}
				}
			}
		}
		// Eight posts with a lamp and a strip of cloth that points the way everything goes.
		for (int i = 0; i < 8; i++) {
			double a = Math.PI * 2 * (i + 0.5) / 8;
			int c = (int) Math.round(18 * Math.cos(a)), s = (int) Math.round(18 * Math.sin(a));
			board.box(c, 1, s, c, 6, s, ash);
			board.set(c, 7, s, lamp);
			for (int k = 1; k <= 5; k++) {
				board.set(c + k, 6 - (k > 3 ? 1 : 0), s, k % 2 == 1 ? red : sheet);
			}
		}
		// Two poles with blankets over them, to carry somebody away on. Nobody has been.
		for (int s = 14; s <= 16; s += 2) {
			board.box(-8, 2, s, -1, 2, s, along);
		}
		board.box(-7, 2, 15, -2, 2, 15, blanket);
		board.set(-8, 1, 14, fence);
		board.set(-8, 1, 16, fence);
		board.set(-1, 1, 14, fence);
		board.set(-1, 1, 16, fence);
		// The table, laid.
		board.box(4, 2, -16, 9, 2, -15, b("spruce_slab[type=top]"));
		for (int c : new int[] {4, 9}) {
			board.set(c, 1, -16, fence);
			board.set(c, 1, -15, fence);
		}
		board.set(5, 3, -15, b("candle[candles=2,lit=true]"));
		board.set(7, 3, -15, b("cake"));
		board.set(8, 3, -16, b("potted_dead_bush"));
		board.set(11, 1, -15, barrel);
		stores.add(new Machine.Store(land.at(FlightLand.LANDS + 11, 1, -15), "landing"));
		board.set(2, 1, -15, b("lectern[facing=west]"));
		landingBook = land.at(FlightLand.LANDS + 2, 1, -15);
		// The tape that was run out from the end of the rail, with a peg wherever somebody has thought of a number.
		for (int c = 6; c <= half; c++) {
			board.set(c, 1, 0, p.machine().rope().apply(Rigging.Way.X));
		}
		return piece("The Landing", board, FlightLand.LANDS, half, -DEEP, 12, true).zone("thin", 0, 1, 0).build();
	}

	/** The tower: four legs, a wheel and a weight on a rope that was let go of and hangs out level down the wind. */
	SetPiece tower() {
		int half = 26, high = 30;
		MachineBoard board = new MachineBoard(-half, half, 0, 40, -half, half);
		MachineBoard.Wood wood = MachineBoard.Wood.of("stripped_spruce_log"), pale = MachineBoard.Wood.of("stripped_oak_log");
		for (int i = 0; i < 4; i++) {
			int c = i < 2 ? -7 : 7, s = i % 2 == 0 ? -7 : 7;
			board.beam(c, 1, s, c / 7.0 * 1.2, high, s / 7.0 * 1.2, 1, 1, wood);
			board.set(c, 0, s, b("polished_deepslate"));
		}
		for (int h : new int[] {8, 16, 23}) {
			int r = (int) Math.round(7 - 5.8 * (h - 1) / (high - 1.0));
			for (int side = -1; side <= 1; side += 2) {
				board.beam(-r, h, side * r, r, h, side * r, 1, 1, pale);
				board.beam(side * r, h, -r, side * r, h, r, 1, 1, pale);
			}
		}
		board.box(-2, high, -2, 2, high, 2, plank);
		board.box(-2, high + 1, -2, -2, high + 1, 2, fence);
		board.box(2, high + 1, -2, 2, high + 1, 2, fence);
		board.set(-2, high + 2, -2, lamp);
		board.round(Direction.Axis.Z, 0.5, high + 3.5, 0, 0, 2.4, 0, b("dark_oak_planks"));
		board.round(Direction.Axis.Z, 0.5, high + 3.5, 0, 0, 1.0, 0, b("polished_deepslate"));
		// Up the inside there is a ladder on one leg, straight up, from the sand to the deck.
		board.box(-3, 1, 3, -3, high, 3, wood.up());
		for (int h = 1; h <= high; h++) {
			board.set(-2, h, 3, b("ladder[facing=east]"));
		}
		board.clear(-2, high + 1, 3);
		// The weight: iron cheeses on a rope. It was let go of and it has got this far.
		for (int c = 3; c <= 17; c++) {
			board.set(c, high + 5, 0, p.machine().rope().apply(Rigging.Way.X));
		}
		board.round(Direction.Axis.X, high + 5.5, 0.5, 18, 21, 2.6, 0, b("iron_block"));
		board.round(Direction.Axis.X, high + 5.5, 0.5, 19, 19, 2.6, 0, b("polished_deepslate"));
		board.round(Direction.Axis.X, high + 5.5, 0.5, 22, 22, 1.2, 0, b("polished_deepslate"));
		// Five stools in a row beside the rail, for the five who saw it.
		for (int i = 0; i < 5; i++) {
			board.set(-20 + i * 3, 1, -9, b("spruce_stairs[facing=" + (i == 3 ? "west" : "north") + "]"));
		}
		board.set(-4, 1, -10, b("lectern[facing=south]"));
		towerBook = land.at(TOWER - 4, 1, -10);
		board.set(-2, 1, -10, barrel);
		stores.add(new Machine.Store(land.at(TOWER - 2, 1, -10), "tower"));
		// The barrow it all came on.
		board.box(-20, 2, 10, -13, 2, 13, plank);
		for (int s : new int[] {9, 14}) {
			board.round(Direction.Axis.Z, -16.5, 2.5, s, s, 2.3, 1.2, b("dark_oak_planks"));
			board.set(-17, 2, s, b("polished_deepslate"));
		}
		board.beam(-13, 2, 10, -7, 3, 10, 1, 1, pale);
		board.beam(-13, 2, 13, -7, 3, 13, 1, 1, pale);
		board.box(-19, 3, 11, -18, 4, 12, barrel);
		stores.add(new Machine.Store(land.at(TOWER - 19, 4, 11), "tower"));
		return piece("The Far End", board, TOWER, half, 0, 40, false).build();
	}
}
