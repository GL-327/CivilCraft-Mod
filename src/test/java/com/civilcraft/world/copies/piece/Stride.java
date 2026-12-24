package com.civilcraft.world.copies.piece;

import com.civilcraft.world.copies.land.Columns;
import com.civilcraft.world.copies.land.Land;
import it.unimi.dsi.fastutil.longs.Long2ObjectOpenHashMap;
import it.unimi.dsi.fastutil.longs.LongArrayList;
import it.unimi.dsi.fastutil.longs.LongOpenHashSet;
import java.util.ArrayList;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.EmptyBlockGetter;
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.LadderBlock;
import net.minecraft.world.level.block.state.BlockState;

/**
 * Walks through a land that is too big to hold: steps and jumps of a block, ladders, water and falls of three. Columns are asked for when
 * somebody comes to them and only the shape of each block is kept.
 */
final class Stride {
	private record Shape(float top, float low, boolean climbs, boolean wet) {
	}

	private final Land land;
	private final int x0, z0, x1, z1, minY, height;
	private final Long2ObjectOpenHashMap<byte[]> columns = new Long2ObjectOpenHashMap<>();
	private final Map<BlockState, Integer> ids = new IdentityHashMap<>();
	private final List<Shape> shapes = new ArrayList<>();
	final LongOpenHashSet seen = new LongOpenHashSet();
	private final LongArrayList order = new LongArrayList();
	/** How far somebody may fall. In a copy where nothing falls properly it is any height. */
	double drop = 3.3;

	Stride(Land land, int x0, int z0, int x1, int z1, int minY, int height) {
		this.land = land;
		this.x0 = x0;
		this.z0 = z0;
		this.x1 = x1;
		this.z1 = z1;
		this.minY = minY;
		this.height = height;
	}

	private Shape at(int x, int y, int z) {
		byte[] column = columns.computeIfAbsent((long) x << 32 | z & 0xffffffffL, key -> {
			BlockState[] states = Columns.one(land, x, z, minY, height);
			byte[] out = new byte[height];
			for (int i = 0; i < height; i++) {
				out[i] = (byte) (int) ids.computeIfAbsent(states[i], this::shape);
			}
			return out;
		});
		return shapes.get(y < minY || y >= minY + height ? 0 : column[y - minY] & 0xff);
	}

	private int shape(BlockState state) {
		var box = state.getBlock() instanceof DoorBlock ? net.minecraft.world.phys.shapes.Shapes.empty() : state.getCollisionShape(EmptyBlockGetter.INSTANCE, BlockPos.ZERO);
		Shape shape = new Shape(box.isEmpty() ? 0 : (float) box.max(Direction.Axis.Y), box.isEmpty() ? 1 : (float) box.min(Direction.Axis.Y), state.getBlock() instanceof LadderBlock, !state.getFluidState().isEmpty());
		int at = shapes.indexOf(shape);
		if (at < 0) {
			shapes.add(shape);
			at = shapes.size() - 1;
		}
		return at;
	}

	private boolean open(int x, int y, int z) {
		Shape s = at(x, y, z);
		return s.top < 0.2 || s.climbs;
	}

	/** How high the feet of somebody are who stands in this block, or NaN where nobody can. */
	double feet(int x, int y, int z) {
		Shape in = at(x, y, z), head = at(x, y + 1, z), under = at(x, y - 1, z);
		if (in.climbs && (head.top < 0.2 || head.climbs)) {
			return y;
		}
		if (in.wet) {
			return head.top < 0.2 || head.climbs ? y : Double.NaN;
		}
		if (in.top >= 0.99 || head.top > 0 && !head.climbs && head.low < Math.max(0.79, in.top - 0.2)) {
			return Double.NaN;
		}
		if (in.top > 0) {
			Shape over = at(x, y + 2, z);
			return in.top > 0.3 && over.top > 0 && over.low < in.top - 0.2 ? Double.NaN : y + in.top;
		}
		return under.top >= 0.99 && under.top < 1.01 ? y : Double.NaN;
	}

	private interface Step {
		void to(long at);
	}

	private void from(long at, Step out) {
		int x = BlockPos.getX(at), y = BlockPos.getY(at), z = BlockPos.getZ(at);
		double h = feet(x, y, z);
		Shape here = at(x, y, z);
		if (here.climbs || here.wet) {
			for (int dy = -1; dy <= 1; dy += 2) {
				if (!Double.isNaN(feet(x, y + dy, z))) {
					out.to(BlockPos.asLong(x, y + dy, z));
				}
			}
		} else if (at(x, y - 1, z).climbs) {
			out.to(BlockPos.asLong(x, y - 1, z));
		}
		for (Direction way : Direction.Plane.HORIZONTAL) {
			int nx = x + way.getStepX(), nz = z + way.getStepZ();
			if (nx < x0 || nx > x1 || nz < z0 || nz > z1) {
				continue;
			}
			for (int ny = y + 1; ny >= Math.max(minY, y - Math.ceil(drop)); ny--) {
				double to = feet(nx, ny, nz);
				if (Double.isNaN(to)) {
					if (ny <= y && !open(nx, ny, nz)) {
						break;
					}
					continue;
				}
				double rise = to - h;
				if (rise > (here.wet ? 1.05 : 1.2)) {
					continue;
				}
				int over = (int) Math.floor(h + 2);
				if (rise > 0.61 && !open(x, over, z) && at(x, over, z).low < h + 2.2 - over) {
					continue;
				}
				if (rise < -drop && !at(nx, ny, nz).wet) {
					break;
				}
				boolean clear = true;
				for (int k = ny + 1; k <= y + 1 && clear; k++) {
					clear = open(nx, k, nz);
				}
				if (clear) {
					out.to(BlockPos.asLong(nx, ny, nz));
				}
				break;
			}
			// Off an edge into water a long way down.
			if (!here.climbs && !here.wet && open(nx, y, nz) && open(nx, y + 1, nz)) {
				int k = y;
				while (k > minY && at(nx, k, nz).top < 0.2 && !at(nx, k, nz).wet) {
					k--;
				}
				if (k < y - 3 && at(nx, k, nz).wet && !Double.isNaN(feet(nx, k, nz))) {
					out.to(BlockPos.asLong(nx, k, nz));
				}
			}
		}
	}

	/** Goes everywhere from a spot. False when nobody can stand there. */
	boolean walk(BlockPos start) {
		if (Double.isNaN(feet(start.getX(), start.getY(), start.getZ()))) {
			return false;
		}
		seen.add(start.asLong());
		order.add(start.asLong());
		for (int i = 0; i < order.size(); i++) {
			from(order.getLong(i), to -> {
				if (seen.add(to)) {
					order.add(to);
				}
			});
		}
		return true;
	}

	/** Places that were reached and have no way back to where the walk began, one of each lot that lies together. */
	List<BlockPos> lost() {
		Long2ObjectOpenHashMap<LongArrayList> back = new Long2ObjectOpenHashMap<>(order.size());
		for (int i = 0; i < order.size(); i++) {
			long at = order.getLong(i);
			from(at, to -> back.computeIfAbsent(to, k -> new LongArrayList(4)).add(at));
		}
		LongOpenHashSet home = new LongOpenHashSet(order.size());
		LongArrayList queue = new LongArrayList();
		queue.add(order.getLong(0));
		home.add(order.getLong(0));
		for (int i = 0; i < queue.size(); i++) {
			LongArrayList before = back.get(queue.getLong(i));
			for (int k = 0; before != null && k < before.size(); k++) {
				if (home.add(before.getLong(k))) {
					queue.add(before.getLong(k));
				}
			}
		}
		Map<Long, BlockPos> lots = new java.util.TreeMap<>();
		for (long at : seen) {
			if (!home.contains(at)) {
				BlockPos pos = BlockPos.of(at);
				lots.putIfAbsent(BlockPos.asLong(pos.getX() >> 4, pos.getY() >> 3, pos.getZ() >> 4), pos);
			}
		}
		return new ArrayList<>(lots.values());
	}

	boolean near(BlockPos at, int radius) {
		for (BlockPos each : BlockPos.betweenClosed(at.offset(-radius, -1, -radius), at.offset(radius, 1, radius))) {
			if (seen.contains(each.asLong())) {
				return true;
			}
		}
		return false;
	}
}
