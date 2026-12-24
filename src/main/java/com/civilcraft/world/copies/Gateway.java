package com.civilcraft.world.copies;

import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Scene;
import com.civilcraft.vfx.Terrain;
import com.civilcraft.vfx.Xf;
import eu.pb4.polymer.virtualentity.api.elements.BlockDisplayElement;
import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.CopperBulbBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/**
 * The doorway MFLUX carries to where one is needed, for a tunnel that opens in the wild and for the way out of a run: a plate with a
 * striped edge, two uprights with a clamp at each corner of the light and a generator beside them. Nothing of it is a block.
 */
public final class Gateway {
	public static final int OPEN_COLOUR = 0x8FD8FF;
	/** How many displays one takes, its light not counted. */
	public static final int PARTS = 18;
	private static final double WIDE = 3.7;
	private static final double HIGH = 5.4;

	private Gateway() {
	}

	/** Builds one on {@code host} with its light looking north and south. Its feet go down to the ground where that falls away. */
	public static Film build(Scene host, Film.View view, float size) {
		double post = WIDE / 2 + 0.42;
		box(host, size, Blocks.CUT_COPPER.waxed().oxidized().defaultBlockState(), 0, -0.4, 0, 6, 0.65, 3);
		for (int side : new int[] {-1, 1}) {
			box(host, size, Blocks.CONCRETE.yellow().defaultBlockState(), 0, -0.36, side * 1.36, 5.6, 0.64, 0.2);
			box(host, size, Blocks.CONCRETE.black().defaultBlockState(), 0, -0.36, side * 1.1, 5.6, 0.63, 0.2);
			double drop = drop(host, side * post * size) / size;
			box(host, size, Blocks.POLISHED_BLACKSTONE.defaultBlockState(), side * post, -0.6 + drop, 0, 0.75, HIGH + 1.3 - drop, 0.95);
			box(host, size, Blocks.COPPER_BLOCK.waxed().exposed().defaultBlockState(), side * (WIDE / 2 + 0.06), 0.2, 0, 0.16, HIGH, 1.1);
			for (double y : new double[] {0.9, HIGH - 0.9}) {
				box(host, size, Blocks.COPPER_BLOCK.waxed().oxidized().defaultBlockState(), side * (WIDE / 2 + 0.2), y, 0, 0.62, 0.62, 1.36);
			}
			box(host, size, Blocks.LIGHTNING_ROD.waxed().weathered().defaultBlockState(), side * post, HIGH + 0.75, 0, 1.1, 1.3, 1.1);
		}
		box(host, size, Blocks.POLISHED_BLACKSTONE.defaultBlockState(), 0, HIGH + 0.2, 0, WIDE + 1.7, 0.6, 0.95);
		Displays.fullBright(box(host, size, Displays.concrete(view.colour()), 0, HIGH + 0.38, 0, WIDE * 0.7, 0.2, 1.02));
		box(host, size, Blocks.COPPER_BULB.waxed().oxidized().defaultBlockState().setValue(CopperBulbBlock.LIT, true), post + 1.5, 0.2, 0.2, 1.1, 1.1, 1.1);
		Film film = Film.hang(host, new Vec3(0, (0.22 + HIGH / 2) * size, 0), Direction.SOUTH, WIDE * size, HIGH * size, false, view);
		double grip = (WIDE / 2 + 0.2) * size;
		film.live(List.of(new Vec3(-grip, 1.2 * size, 0), new Vec3(grip, 1.2 * size, 0), new Vec3(-grip, (HIGH - 0.6) * size, 0), new Vec3(grip, (HIGH - 0.6) * size, 0)));
		host.at(2, () -> film.open(12));
		return film;
	}

	/** A block stretched to a box that stands on {@code y} round the middle {@code x} and {@code z}. */
	private static BlockDisplayElement box(Scene host, float size, BlockState state, double x, double y, double z, double w, double h, double d) {
		return host.add(Displays.block(state, Xf.at(0, 0, 0).scale((float) w * size, (float) h * size, (float) d * size).pivot(0.5f, 0, 0.5f).move(x * size, y * size, z * size)));
	}

	/** How far the ground lies under the plate at one of the feet, as a number below zero. */
	private static double drop(Scene host, double x) {
		Vec3 at = host.pos();
		double y = Terrain.surface(host.level(), at.x + x, at.z, at.y, 4, 5, new BlockPos.MutableBlockPos());
		return Double.isNaN(y) ? 0 : Math.clamp(y - at.y, -3.5, 0);
	}
}
