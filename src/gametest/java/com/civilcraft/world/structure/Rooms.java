package com.civilcraft.world.structure;

import java.util.ArrayList;
import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.CollisionContext;

/** Finds spots inside a building from which somebody on foot sees the most of a room. */
public final class Rooms {
	private static final double EYES = 1.62;
	private static final int[] ACROSS = {-38, -20, 0, 20, 38};
	private static final int[] DOWN = {-12, 4, 18};

	private Rooms() {
	}

	/** A spot and the way to look from it, as x, y, z, yaw and pitch. */
	private record View(double[] at, double score) {
	}

	/**
	 * Up to {@code most} views of a room in the world, the best first. Two never look the same way from the same side. Empty when nobody fits in.
	 */
	public static List<double[]> in(ServerLevel level, BlockPos low, BlockPos high, int most) {
		int wide = high.getX() - low.getX() + 1, deep = high.getZ() - low.getZ() + 1;
		double across = Math.hypot(wide, deep);
		int step = Math.max(1, Math.min(wide, deep) / 7);
		List<View> views = new ArrayList<>();
		for (int x = low.getX(); x <= high.getX(); x += step) {
			for (int z = low.getZ(); z <= high.getZ(); z += step) {
				BlockPos feet = standing(level, x, low.getY(), Math.min(high.getY() - 1, low.getY() + 2), z);
				if (feet == null) {
					continue;
				}
				Vec3 eyes = new Vec3(x + 0.5, feet.getY() + EYES, z + 0.5);
				for (int yaw = 0; yaw < 360; yaw += 30) {
					views.add(new View(new double[] {x + 0.5, feet.getY(), z + 0.5, yaw, 6}, seen(level, eyes, yaw, across)));
				}
			}
		}
		views.sort(java.util.Comparator.comparingDouble(view -> -view.score()));
		List<double[]> chosen = new ArrayList<>();
		for (View view : views) {
			if (chosen.size() >= most) {
				break;
			}
			boolean other = chosen.stream().allMatch(each -> Math.hypot(each[0] - view.at()[0], each[2] - view.at()[2]) > across * 0.35 && Math.abs(turn(each[3] - view.at()[3])) > 80);
			if (other) {
				chosen.add(view.at());
			}
		}
		return chosen;
	}

	/**
	 * Up to {@code most} views from under the roofs of a building whose rooms have no names, over all its floors, the best first. No two are of
	 * the same part of the same floor. What can be seen outside through a door or a window counts for next to nothing.
	 */
	public static List<double[]> under(ServerLevel level, BlockPos low, BlockPos high, int most) {
		AABB inside = new AABB(low.getX(), low.getY(), low.getZ(), high.getX() + 1, high.getY() + 1, high.getZ() + 1);
		List<View> views = new ArrayList<>();
		for (int x = low.getX() + 1; x < high.getX(); x += 3) {
			for (int z = low.getZ() + 1; z < high.getZ(); z += 3) {
				for (int y = low.getY() + 1; y < high.getY(); y++) {
					BlockPos feet = standing(level, x, y, y, z);
					if (feet == null || !roofed(level, feet)) {
						continue;
					}
					Vec3 eyes = new Vec3(x + 0.5, y + EYES, z + 0.5);
					for (int yaw = 0; yaw < 360; yaw += 45) {
						double sum = 0;
						for (int side : ACROSS) {
							for (int down : DOWN) {
								Vec3 hit = level.clip(new ClipContext(eyes, eyes.add(Vec3.directionFromRotation(down, yaw + side).scale(60)), ClipContext.Block.VISUAL, ClipContext.Fluid.NONE, CollisionContext.empty())).getLocation();
								double sight = hit.distanceTo(eyes);
								sum += sight < 1.8 ? -4 : inside.contains(hit) ? Math.sqrt(Math.min(sight, 30)) : 0.5;
							}
						}
						views.add(new View(new double[] {x + 0.5, y, z + 0.5, yaw, 6}, sum));
					}
				}
			}
		}
		views.sort(java.util.Comparator.comparingDouble(view -> -view.score()));
		List<double[]> chosen = new ArrayList<>();
		for (View view : views) {
			if (chosen.size() >= most || view.score() < 15) {
				break;
			}
			if (chosen.stream().allMatch(each -> Math.abs(each[1] - view.at()[1]) > 3 || Math.hypot(each[0] - view.at()[0], each[2] - view.at()[2]) > 14)) {
				chosen.add(view.at());
			}
		}
		return chosen;
	}

	/** Whether somebody can stand there. */
	static boolean stands(ServerLevel level, BlockPos feet) {
		return standing(level, feet.getX(), feet.getY(), feet.getY(), feet.getZ()) != null;
	}

	static boolean roofed(ServerLevel level, BlockPos feet) {
		for (int up = 2; up < 16; up++) {
			if (!open(level, feet.above(up))) {
				return true;
			}
		}
		return false;
	}

	/** How much of a room lies before somebody's eyes. What stands right in front of them spoils a view. */
	private static double seen(ServerLevel level, Vec3 eyes, int yaw, double across) {
		double sum = 0;
		for (int side : ACROSS) {
			for (int down : DOWN) {
				Vec3 way = Vec3.directionFromRotation(down, yaw + side);
				Vec3 far = eyes.add(way.scale(across));
				double sight = level.clip(new ClipContext(eyes, far, ClipContext.Block.VISUAL, ClipContext.Fluid.NONE, CollisionContext.empty())).getLocation().distanceTo(eyes);
				sum += sight < 1.8 ? -across * 0.4 : Math.sqrt(sight);
			}
		}
		return sum;
	}

	private static BlockPos standing(ServerLevel level, int x, int from, int to, int z) {
		for (int y = from; y <= to; y++) {
			BlockPos feet = new BlockPos(x, y, z);
			if (open(level, feet) && open(level, feet.above()) && !open(level, feet.below())) {
				return feet;
			}
		}
		return null;
	}

	private static boolean open(ServerLevel level, BlockPos pos) {
		return level.getBlockState(pos).getCollisionShape(level, pos).isEmpty() && level.getFluidState(pos).isEmpty();
	}

	private static double turn(double degrees) {
		double turned = ((degrees % 360) + 360) % 360;
		return turned > 180 ? turned - 360 : turned;
	}
}
