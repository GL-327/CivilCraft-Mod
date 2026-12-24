package com.civilcraft.world.copies.piece;

import com.mojang.math.Transformation;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.world.phys.Vec3;
import org.joml.Quaternionf;
import org.joml.Vector3f;

/**
 * The great wall of E12 for somebody who is too far off to be sent its blocks, and that is everybody who stands in front of it: it is a thousand
 * wide and its top is four hundred blocks from the lake. A picture of it, one pixel for a block, is cut into sheets along its ramps, and each
 * sheet leans the way the rock leans there. They are drawn nearer in the same direction as the real thing, where the fog does not reach. Only what
 * has no blocks is drawn, so walking up to it the sheets go and the rock comes.
 *
 * <p>Places are counted from the middle of the wall and heights are the world's.
 */
public final class CrossingFar {
	/** How wide a sheet is, how high one is at most and how high the whole picture is. */
	public static final int WIDE = 64, MOST = 96, LOW = CrossingRoad.LAKE - 2, HIGH = 318;
	/** How far a sheet reaches over into the ones beside it, so that no sky shows between two that lean differently. */
	private static final int LAP = 3;
	/** Two storeys that meet are in two pictures, so that no sheet shows a strip of the next one. */
	public static final int PICTURES = 2;
	/** How far back the pictures lie in their models, as tools/crossing_far.py writes them, and how much of its height the most upright one leans back. */
	public static final double LIES = Math.toRadians(60);
	private static final double LEAST = 0.02;

	/** A sheet: the part of the picture it shows, which of the two pictures that is in, and where its low left corner, its foot and its left side lie. */
	public record Sheet(int number, int picture, int x0, int y0, int x1, int y1, Vec3 corner, Vec3 along, Vec3 up) {
		/** The nearest place on it to an eye, on the ground. */
		public double near(Vec3 eye) {
			double best = Double.MAX_VALUE;
			for (int i = 0; i <= 4; i++) {
				for (int j = 0; j <= 2; j++) {
					Vec3 at = corner.add(along.scale(i / 4.0)).add(up.scale(j / 2.0));
					best = Math.min(best, Math.hypot(at.x - eye.x, at.z - eye.z));
				}
			}
			return best;
		}

		public double far(Vec3 eye) {
			double most = 0;
			for (int i = 0; i < 4; i++) {
				Vec3 at = corner.add(along.scale(i & 1)).add(up.scale(i >> 1));
				most = Math.max(most, Math.hypot(at.x - eye.x, at.z - eye.z));
			}
			return most;
		}

		public Vec3 middle() {
			return corner.add(along.scale(0.5)).add(up.scale(0.5));
		}

		/** Whether an eye is before it. From behind there is the other side of the mountain. */
		public boolean faces(Vec3 eye) {
			return eye.subtract(corner).dot(along.cross(up)) > 0;
		}
	}

	private static volatile List<Sheet> sheets;

	private CrossingFar() {
	}

	/** By how much something is drawn nearer that is so far away, for somebody who is sent {@code sees} blocks of land. What is further off stays behind what is not. */
	public static double nearer(double far, double sees) {
		if (far <= sees) {
			return 1;
		}
		double over = far - sees;
		return sees * (0.80 + 0.17 * over / (over + 500)) / far;
	}

	/**
	 * The transform that lays a picture over a piece of a plane that stands on a level foot: its low left corner at a place, its foot along one way and its
	 * left side up another. The game lights a picture by the side of a block it is nearest to in its model, and from one that stands up it takes a quarter
	 * of the light or half of it, by how it leans. So these lie far enough back in their models to count as tops and are set up again here.
	 */
	public static Transformation upright(Vec3 corner, Vec3 along, Vec3 up) {
		Vec3 back = new Vec3(along.z, 0, -along.x).normalize();
		Vec3 left = up.add(back.scale(Math.max(0, up.y * LEAST - up.dot(back))));
		// What goes up is made out of the height of the model and what goes back out of its depth.
		Vec3 deep = new Vec3(-left.x, 0, -left.z).scale(1 / Math.sin(LIES));
		double turn = 0.5 * Math.atan2(2 * along.dot(deep), along.lengthSqr() - deep.lengthSqr()), cos = Math.cos(turn), sin = Math.sin(turn);
		Vec3 x = along.scale(cos).add(deep.scale(sin)), z = deep.scale(cos).subtract(along.scale(sin));
		return new Transformation(new Vector3f((float) corner.x, (float) corner.y, (float) corner.z), new Quaternionf().rotationY((float) Math.atan2(-x.z, x.x)),
			new Vector3f((float) x.length(), (float) (left.y / Math.cos(LIES)), (float) z.length()), new Quaternionf().rotationY((float) turn));
	}

	/** Whether a pixel of the picture shows a storey of the wall. */
	public static int storey(int px, int y) {
		CrossingWall.Slice s = CrossingWall.slice(px);
		return y >= s.ridge || s.at(y) < -1.0E5 ? -1 : s.storey[y - CrossingWall.LOW];
	}

	/** All of them, from the west end up and on to the east end. Worked out once. */
	public static List<Sheet> sheets() {
		List<Sheet> all = sheets;
		if (all == null) {
			all = new ArrayList<>();
			Edge[] left = edges(CrossingWall.WEST);
			for (int x0 = CrossingWall.WEST; x0 < CrossingWall.EAST; x0 += WIDE) {
				int x1 = Math.min(x0 + WIDE, CrossingWall.EAST);
				Edge[] right = edges(x1);
				for (int storey = 0; storey <= 6; storey++) {
					int low = Integer.MAX_VALUE, high = Integer.MIN_VALUE;
					for (int x = x0; x < x1; x += 3) {
						for (int y = LOW; y < HIGH; y++) {
							if (storey(x, y) == storey) {
								low = Math.min(low, y);
								high = Math.max(high, y + 1);
							}
						}
					}
					Edge a = left[storey] == null ? right[storey] : left[storey], b = right[storey] == null ? a : right[storey];
					if (high - low < 3 || a == null) {
						continue;
					}
					int parts = Math.ceilDiv(high - low, MOST);
					for (int part = 0; part < parts; part++) {
						all.add(sheet(all.size(), storey, x0, x1, low + (high - low) * part / parts, low + (high - low) * (part + 1) / parts, a, b, (low + high) / 2.0));
					}
				}
				left = right;
			}
			sheets = all = List.copyOf(all);
		}
		return all;
	}

	/** How the rock of a storey stands at a column: how far south it is at nought and by how much more for each block up. */
	private record Edge(double at, double lean) {
		double z(double y) {
			return at + lean * y;
		}
	}

	/**
	 * A sheet between two such edges. Its neighbour starts from the edge it ends at, so the storey is one band that folds. Somebody on the road looks along
	 * the wall, and from there every step between two sheets would stand out like a tooth.
	 */
	private static Sheet sheet(int number, int storey, int x0, int x1, int y0, int y1, Edge a, Edge b, double mid) {
		double high = Math.clamp((a.lean + b.lean) / 2, -2.5, 0.4), east = (b.z(mid) - a.z(mid)) / (x1 - x0);
		int from = Math.max(CrossingWall.WEST, x0 - LAP), to = Math.min(CrossingWall.EAST, x1 + LAP);
		// A little behind the rock, so that where both are there it is the rock that is seen.
		Vec3 corner = new Vec3(from, y0, a.z(mid) + east * (from - x0) + high * (y0 - mid) - 3);
		return new Sheet(number, storey % PICTURES, from, y0, to, y1, corner, new Vec3(to - from, 0, east * (to - from)), new Vec3(0, y1 - y0, high * (y1 - y0)));
	}

	/** The edges of every storey at a column, null for one that is not there. How it leans is asked of a wide stretch and where it lies of a narrower one. */
	private static Edge[] edges(int px) {
		double[][] wide = gather(px, 170, null), near = gather(px, 58, wide);
		Edge[] all = new Edge[7];
		for (int i = 0; i < 7; i++) {
			if (wide[i][0] >= 4) {
				double lean = lean(wide[i]);
				all[i] = new Edge(near[i][0] < 4 ? wide[i][2] / wide[i][0] - lean * wide[i][1] / wide[i][0] : near[i][5] / near[i][0], lean);
			}
		}
		return all;
	}

	private static double lean(double[] sum) {
		double y = sum[1] / sum[0], z = sum[2] / sum[0];
		return Math.clamp((sum[4] / sum[0] - y * z) / (sum[3] / sum[0] - y * y + 20), -2.5, 0.4);
	}

	/** Sums over the rock of each storey up to so far from a column, whatever is nearer counting for more: how much there is, its height, how far south it is, both together and where it would be at nought. */
	private static double[][] gather(int px, int reach, double[][] leans) {
		double[][] sums = new double[7][6];
		for (int x = Math.max(px - reach, CrossingWall.WEST); x < Math.min(px + reach, CrossingWall.EAST); x += 4) {
			CrossingWall.Slice s = CrossingWall.slice(x);
			double w = 1 - Math.abs(x + 0.5 - px) / (reach + 1);
			for (int y = LOW; y < HIGH; y += 3) {
				int storey = storey(x, y);
				if (storey >= 0) {
					double z = s.at(y);
					double[] sum = sums[storey];
					sum[0] += w;
					sum[1] += y * w;
					sum[2] += z * w;
					sum[3] += (double) y * y * w;
					sum[4] += y * z * w;
					sum[5] += leans == null ? 0 : (z - lean(leans[storey]) * y) * w;
				}
			}
		}
		return sums;
	}
}
