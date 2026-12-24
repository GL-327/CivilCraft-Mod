package com.civilcraft.world.copies.piece;

import com.civilcraft.vfx.Scene;
import java.util.List;
import java.util.function.BiConsumer;
import java.util.function.Consumer;
import net.minecraft.core.BlockPos;

/**
 * Something in a set piece that moves: a head that turns, a lift that rises, an elephant that walks. It is never a mob. The
 * piece is built of blocks that stand still, and at a few spots near each person a handful of display blocks are shown moving
 * over them. {@link Motion} picks the spots, within a hard budget, and takes them away when nobody is near.
 */
public interface Mover {
	/** Display elements one spot shows. At most {@link Motion#MOST_ELEMENTS}. */
	int elements();

	/** Every spot within {@code range} blocks of a column. */
	void spots(int x, int z, int range, Consumer<BlockPos> into);

	/** Adds what moves at one spot to a scene anchored there, and how it moves with {@link Scene#every}. The scene is started after. */
	void show(Scene scene, BlockPos spot);

	/** A mover at a list of spots. */
	static Mover at(int elements, List<BlockPos> spots, BiConsumer<Scene, BlockPos> show) {
		return new Mover() {
			@Override
			public int elements() {
				return elements;
			}

			@Override
			public void spots(int x, int z, int range, Consumer<BlockPos> into) {
				for (BlockPos spot : spots) {
					if (Math.abs(spot.getX() - x) <= range && Math.abs(spot.getZ() - z) <= range) {
						into.accept(spot);
					}
				}
			}

			@Override
			public void show(Scene scene, BlockPos spot) {
				show.accept(scene, spot);
			}
		};
	}

	/**
	 * A mover on a grid: spots every {@code stepX} by {@code stepZ} from {@code x0, z0} at height {@code y}, kept where {@code keep}
	 * says. Ranks of figures go to the horizon this way and only the few near somebody ever move.
	 */
	static Mover grid(int elements, int x0, int y, int z0, int stepX, int stepZ, java.util.function.Predicate<BlockPos> keep, BiConsumer<Scene, BlockPos> show) {
		return new Mover() {
			@Override
			public int elements() {
				return elements;
			}

			@Override
			public void spots(int x, int z, int range, Consumer<BlockPos> into) {
				for (int i = Math.ceilDiv(x - range - x0, stepX); i <= Math.floorDiv(x + range - x0, stepX); i++) {
					for (int j = Math.ceilDiv(z - range - z0, stepZ); j <= Math.floorDiv(z + range - z0, stepZ); j++) {
						BlockPos spot = new BlockPos(x0 + i * stepX, y, z0 + j * stepZ);
						if (keep.test(spot)) {
							into.accept(spot);
						}
					}
				}
			}

			@Override
			public void show(Scene scene, BlockPos spot) {
				show.accept(scene, spot);
			}
		};
	}
}
