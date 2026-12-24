package com.civilcraft.world.copies.piece;

import com.civilcraft.core.Ids;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Scene;
import com.civilcraft.vfx.Xf;
import com.civilcraft.world.copies.Blk;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Consumer;
import java.util.function.Function;
import net.minecraft.core.BlockPos;
import net.minecraft.core.component.DataComponents;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.phys.Vec3;

/**
 * The small bobs of F11. They hang on a line from an arm beside the road, on the ramps, in the streets and in the level itself, and not one
 * of them hangs straight. All of them point where the great one in the sky is.
 */
public final class Bobs {
	/** How far a bob is out when everything leans as much as it can: about forty degrees. */
	private static final double OUT = 0.85;
	/** Display elements each of them shows. */
	private static final int PARTS = 2;
	private static volatile Function<ServerLevel, Vec3> leans = level -> Vec3.ZERO;

	/** The end of an arm something hangs from: the block under it, and how long the line is. */
	public record Hook(BlockPos at, double line) {
	}

	private Bobs() {
	}

	/** Says where everybody learns from which way things lean in a world: 1 long at the most. */
	public static void follow(Function<ServerLevel, Vec3> how) {
		leans = how;
	}

	static Mover at(List<Hook> hooks) {
		Map<BlockPos, Hook> all = new HashMap<>();
		hooks.forEach(hook -> all.put(hook.at, hook));
		return Mover.at(PARTS, hooks.stream().map(Hook::at).toList(), (scene, spot) -> hang(scene, new Vec3(0, 1, 0), all.get(spot).line, 1.3f, 0.045f));
	}

	/** The line inside the level on its plinth, which goes the same way as all the others. */
	static Mover level(BlockPos at) {
		return Mover.at(PARTS, List.of(at), (scene, spot) -> hang(scene, new Vec3(0, 0.83, 0), 0.34, 0.42f, 0.018f));
	}

	/** One on every post in the middle of the ramps. */
	static Mover ramps(Pyramid pyramid) {
		return new Mover() {
			@Override
			public int elements() {
				return PARTS;
			}

			@Override
			public void spots(int x, int z, int range, Consumer<BlockPos> into) {
				pyramid.arms(x, z, range, into);
			}

			@Override
			public void show(Scene scene, BlockPos spot) {
				hang(scene, new Vec3(0, 1, 0), 1.35, 1, 0.04f);
			}
		};
	}

	/** A line from a place over the middle of the scene's block, with a bob on its end. */
	private static void hang(Scene scene, Vec3 from, double line, float size, float thick) {
		ItemStack stack = new ItemStack(Items.PAPER);
		stack.set(DataComponents.ITEM_MODEL, Ids.of("pyramid/bob_small"));
		var cord = scene.add(Displays.block(Blk.of("brown_wool"), cord(from, new Vec3(0, -1, 0), line, thick)));
		var bob = scene.add(Displays.item(stack, bob(from, new Vec3(0, -1, 0), line, size)));
		Runnable swing = () -> {
			Vec3 lean = leans.apply(scene.level()), way = new Vec3(lean.x * OUT, -1, lean.z * OUT).normalize();
			scene.tween(cord, cord(from, way, line, thick), 5);
			scene.tween(bob, bob(from, way, line, size), 5);
		};
		scene.at(1, swing);
		scene.every(5, swing);
	}

	private static Xf cord(Vec3 from, Vec3 way, double line, float thick) {
		return Xf.at(from.add(way.scale(line / 2))).aim(way.x, way.y, way.z).scale(thick, thick, (float) line).centered();
	}

	private static Xf bob(Vec3 from, Vec3 way, double line, float size) {
		return Xf.at(from.add(way.scale(line))).rotate(new org.joml.Quaternionf().rotationTo(0, -1, 0, (float) way.x, (float) way.y, (float) way.z)).scale(size);
	}
}
