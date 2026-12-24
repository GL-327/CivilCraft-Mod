package com.civilcraft.world.copies;

import com.civilcraft.world.structure.Placer;
import com.civilcraft.world.structure.StructureSpec;
import java.util.Locale;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;

/** Measures how well a structure sits in the land: how far the ground falls away from its edge and how high it stands over it. */
public final class Ledges {
	private static final int MOST = 28;

	private Ledges() {
	}

	public static String of(ServerLevel level, CopySites.Placed placed) {
		StructureSpec spec = placed.spec();
		int floor = placed.y() + placed.sink();
		int edges = 0, falls = 0, rises = 0, worstFall = 0, worstRise = 0, high = 0;
		BlockPos.MutableBlockPos at = new BlockPos.MutableBlockPos();
		for (int sx = 0; sx < spec.sizeX(); sx++) {
			for (int sz = 0; sz < spec.sizeZ(); sz++) {
				if (!Banks.footed(spec.lowest(sx, sz), Math.max(0, placed.sink()))) {
					continue;
				}
				for (int[] side : new int[][] {{1, 0}, {-1, 0}, {0, 1}, {0, -1}}) {
					int nx = sx + side[0], nz = sz + side[1];
					if (nx >= 0 && nz >= 0 && nx < spec.sizeX() && nz < spec.sizeZ() && Banks.footed(spec.lowest(nx, nz), Math.max(0, placed.sink()))) {
						continue;
					}
					int[] turned = Placer.turn(spec, placed.rotation(), nx, nz);
					int x = placed.x() + turned[0], z = placed.z() + turned[1], fall = 0, rise = 0;
					while (fall < MOST && !level.getBlockState(at.set(x, floor - fall, z)).isSolid()) {
						fall++;
					}
					while (fall == 0 && rise < MOST && level.getBlockState(at.set(x, floor + 1 + rise, z)).isSolid()) {
						rise++;
					}
					edges++;
					falls += fall;
					rises += rise;
					worstFall = Math.max(worstFall, fall);
					worstRise = Math.max(worstRise, rise);
					high += fall > 3 || rise > 4 ? 1 : 0;
				}
			}
		}
		return String.format(Locale.ROOT, "falls %.1f (worst %d), rises %.1f (worst %d), %d%% of the edge is a wall", falls / (double) Math.max(1, edges), worstFall,
			rises / (double) Math.max(1, edges), worstRise, high * 100 / Math.max(1, edges));
	}
}
