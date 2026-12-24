package com.civilcraft.world.copies.piece;

import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.land.Column;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.SlabBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.SlabType;

/**
 * Where the people lived who were sent to F11: the inner part of the first corner of the ramp they called the third, a hundred and forty
 * seven blocks up. They meant to finish the pyramid. There are two tents in the shape of the thing it was made from, a table with the
 * plans, a board that says how far everybody has got, and the post the rope of their own sledge is tied off to.
 *
 * <p>Places are counted from the corner of the stone, {@code u} east and {@code v} south. The way up goes round the outside of it.
 */
public final class PyramidCamp {
	/** How far it goes from the corner of the stone each way. */
	static final int SIZE = 17;
	/** The column its first block is in, from the middle of the pyramid both ways. */
	static final int FIRST = (int) Math.floor(Pyramid.BEND);
	/** The post with the rope round it. */
	private static final int POST_U = 7, POST_V = 3;
	/** The board: its west end, how wide it is, the row it stands in and how high its lowest signs are. */
	private static final int BOARD_U = 5, BOARD_WIDE = 7, BOARD_V = 15, BOARD_LOW = 2;

	private final Pyramid pyramid;
	private final Pyramid.Palette p;
	private final BlockState post = Blk.of("stripped_spruce_log"), logX = Blk.of("stripped_spruce_log[axis=x]"), logZ = Blk.of("stripped_spruce_log[axis=z]"), plank = Blk.of("spruce_planks"), dark = Blk.of("dark_oak_planks"),
		slab = Blk.of("spruce_slab"), top = Blk.of("spruce_slab[type=top]"), fence = Blk.of("spruce_fence"), shade = Blk.of("white_wool_slab[type=top]"), shadeOff = Blk.of("light_gray_wool_slab[type=top]"), carpet = Blk.of("white_carpet"),
		lantern = Blk.of("lantern"), hanging = Blk.of("lantern[hanging=true]"), barrel = Blk.of("barrel[facing=up]"), crate = Blk.of("barrel[facing=south]"), pot = Blk.of("decorated_pot"),
		mark = Blk.of("oak_wall_sign[facing=south]"), glow = Blk.of("light[level=13]");
	private final BlockState[] canvas = slopes("white"), patched = slopes("light_gray");
	private final BlockState[][] bed = {{Blk.of("white_bed[facing=north,part=head]"), Blk.of("white_bed[facing=north,part=foot]")}, {Blk.of("white_bed[facing=west,part=head]"), Blk.of("white_bed[facing=west,part=foot]")}};

	PyramidCamp(Pyramid pyramid, Pyramid.Palette palette) {
		this.pyramid = pyramid;
		this.p = palette;
	}

	/** The signs on the board, the upper row first and each row from left to right. They face whoever comes by with a sledge. */
	public List<BlockPos> signs() {
		List<BlockPos> all = new ArrayList<>();
		for (int row = 1; row >= 0; row--) {
			for (int i = 0; i < BOARD_WIDE; i++) {
				all.add(pyramid.at(FIRST + BOARD_U + i, Pyramid.CORNER + BOARD_LOW + row, FIRST + BOARD_V + 1));
			}
		}
		return all;
	}

	/** Where the bob on the survey stand hangs. */
	Bobs.Hook hook() {
		return new Bobs.Hook(pyramid.at(FIRST + 14, Pyramid.CORNER + 3, FIRST + 12), 1.2);
	}

	/** The low corner of all of it and how far it goes. */
	public BlockPos low() {
		return pyramid.at(FIRST, Pyramid.CORNER + 1, FIRST);
	}

	/** Cloth that goes up to the east, the west, the south and the north. */
	private static BlockState[] slopes(String colour) {
		return new BlockState[] {Blk.of(colour + "_wool_stairs[facing=east]"), Blk.of(colour + "_wool_stairs[facing=west]"), Blk.of(colour + "_wool_stairs[facing=south]"), Blk.of(colour + "_wool_stairs[facing=north]")};
	}

	private void set(Column c, int h, BlockState state) {
		c.set(pyramid.base + Pyramid.CORNER + h, state);
	}

	void lay(Column c, int u, int v) {
		if (u < 0 || v < 0 || u > SIZE || v > SIZE) {
			return;
		}
		if (u < SIZE && v < SIZE && Math.floorMod(u * 3 + v * 5, 11) == 0) {
			// Boards here and there, where the bricks had worn hollow.
			set(c, 0, plank);
		}
		tie(c, u, v);
		tent(c, u - 10, v - 1, 7, true);
		tent(c, v - 8, u, 6, false);
		table(c, u - 7, v - 9);
		board(c, u, v);
		stand(c, u - 14, v - 12);
		if (u == 1 && v == 1) {
			// A mast with a lamp that can be seen from the river.
			for (int h = 1; h < 9; h++) {
				set(c, h, h < 3 ? post : fence);
			}
			set(c, 9, lantern);
		} else if (u == 2 && v == 1) {
			set(c, 8, glow);
		} else if (u <= 3 && v >= 3 && v <= 5) {
			// Everything they carried up and never opened.
			set(c, 1, (u + v) % 2 == 0 ? barrel : crate);
			if (u < 2 && v == 4) {
				set(c, 2, barrel);
			}
		} else if (u == 5 && v == 6) {
			set(c, 1, Blk.of("campfire[lit=false]"));
		} else if (u == 4 && v == 7 || u == 6 && v == 7) {
			set(c, 1, Blk.of("spruce_stairs[facing=south]"));
		} else if (u == 16 && v <= 1) {
			set(c, 1, pot);
		}
	}

	/** Their sledge stands just below, and its rope comes up and goes three times round this. */
	private void tie(Column c, int u, int v) {
		int du = u - POST_U, dv = v - POST_V;
		if (du == 0 && dv == 0) {
			for (int h = 1; h <= 4; h++) {
				set(c, h, h == 4 ? Blk.of("stripped_spruce_wood") : post);
			}
			return;
		}
		if (Math.abs(du) == 1 && v < POST_V) {
			set(c, 1, p.ropeZ());
			return;
		}
		if (Math.abs(du) + Math.abs(dv) == 1) {
			for (int h = 1; h <= 3; h++) {
				set(c, h, du == 0 ? p.ropeX() : p.ropeZ());
			}
		}
	}

	/** A tent as the level is: two sides that lean on each other, open at both ends. {@code across} and {@code along} are counted from its corner. */
	private void tent(Column c, int across, int along, int longer, boolean first) {
		if (across < 0 || across > 6 || along < 0 || along >= longer) {
			return;
		}
		int side = Math.min(across, 6 - across);
		boolean end = along == 0 || along == longer - 1;
		if (side == 3) {
			set(c, 4, first ? logZ : logX);
			if (end) {
				set(c, 5, slab);
			} else if (along == longer / 2) {
				set(c, 3, hanging);
			}
		} else {
			// The one patch is where somebody came back to it in the dark.
			set(c, side + 1, (across == 1 && along == 2 ? patched : canvas)[first ? across < 3 ? 0 : 1 : across < 3 ? 2 : 3]);
		}
		if (side < 2 || end) {
			return;
		}
		if (across == 2 && along <= 2) {
			set(c, 1, bed[first ? 0 : 1][along - 1]);
		} else if (across == 4 && along == longer - 2) {
			set(c, 1, barrel);
		} else {
			set(c, 1, carpet);
		}
	}

	/** The plans, under a cloth on four poles. */
	private void table(Column c, int du, int dv) {
		if (du < 0 || du > 5 || dv < 0 || dv > 4) {
			return;
		}
		boolean pole = (du == 0 || du == 5) && (dv == 0 || dv == 4);
		if (pole) {
			for (int h = 1; h <= 3; h++) {
				set(c, h, fence);
			}
		}
		boolean hem = dv == 0 || dv == 4;
		set(c, hem ? 4 : 5, (du % 3 == 1 ? shadeOff : shade).setValue(SlabBlock.TYPE, hem ? SlabType.TOP : SlabType.BOTTOM));
		if (dv == 2 && du >= 1 && du <= 4) {
			set(c, 1, du == 1 ? Blk.of("cartography_table") : du == 4 ? Blk.of("lectern[facing=south]") : top);
			if (du == 2) {
				// The whole of it, as they meant it to be.
				set(c, 2, Blk.of("smooth_quartz_stairs[facing=east]"));
			} else if (du == 3) {
				set(c, 2, Blk.of("smooth_quartz_stairs[facing=west]"));
			}
		} else if (dv == 2 && du == 5) {
			set(c, 1, crate);
		} else if (dv == 1 && du == 3) {
			set(c, 4, hanging);
		}
	}

	private void board(Column c, int u, int v) {
		int i = u - BOARD_U;
		if (v == BOARD_V && i >= -1 && i <= BOARD_WIDE) {
			boolean leg = i == -1 || i == BOARD_WIDE;
			for (int h = 1; h <= 5; h++) {
				if (leg) {
					set(c, h, post);
				} else if (h >= BOARD_LOW && h <= BOARD_LOW + 2) {
					set(c, h, dark);
				}
			}
			set(c, 5, logX);
			if (!leg && (i == 1 || i == BOARD_WIDE - 2)) {
				set(c, 6, lantern);
			}
		} else if (v == BOARD_V + 1 && i >= 0 && i < BOARD_WIDE) {
			set(c, BOARD_LOW, mark);
			set(c, BOARD_LOW + 1, mark);
		}
	}

	/** A stand with three legs and a line in it, for finding out whether the board is straight. */
	private void stand(Column c, int du, int dv) {
		if (du == 0 && dv == 0) {
			set(c, 4, top);
		} else if ((Math.abs(du) == 1 && dv == 1 || du == 0 && dv == -1)) {
			for (int h = 1; h <= 3; h++) {
				set(c, h, fence);
			}
			set(c, 4, slab);
		}
	}
}
