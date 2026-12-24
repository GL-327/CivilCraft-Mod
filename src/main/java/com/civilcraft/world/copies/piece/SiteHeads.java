package com.civilcraft.world.copies.piece;

import com.civilcraft.world.copies.Archers;
import com.civilcraft.world.copies.CopySites;
import com.civilcraft.world.structure.StructureSpec;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.function.Consumer;
import net.minecraft.core.BlockPos;
import org.jspecify.annotations.Nullable;

/** The clay archers that kneel in a copy's structures instead of in a pit, so that their heads turn like all the others. */
public final class SiteHeads implements ClayArmy.Kneeling {
	/** Where the heads are in each structure, which is read through once. */
	private static final Map<String, List<int[]>> IN = new ConcurrentHashMap<>();
	private final CopySites sites;

	public SiteHeads(CopySites sites) {
		this.sites = sites;
	}

	static List<int[]> in(@Nullable StructureSpec spec) {
		return spec == null ? List.of() : IN.computeIfAbsent(spec.id(), id -> {
			List<int[]> found = new ArrayList<>();
			for (int x = 0; x < spec.sizeX(); x++) {
				for (int y = 0; y < spec.sizeY(); y++) {
					for (int z = 0; z < spec.sizeZ(); z++) {
						if (Archers.isHead(spec.state(x, y, z))) {
							found.add(new int[] {x, y, z});
						}
					}
				}
			}
			return List.copyOf(found);
		});
	}

	/** Every head of one structure. */
	public static List<BlockPos> of(CopySites.Placed placed) {
		return in(placed.spec()).stream().map(at -> placed.at(at[0], at[1], at[2])).toList();
	}

	@Override
	public void heads(int x, int z, int range, Consumer<BlockPos> into) {
		for (CopySites.Placed placed : sites.near(x, z, range + 48)) {
			for (int[] at : in(placed.spec())) {
				BlockPos head = placed.at(at[0], at[1], at[2]);
				if (Math.abs(head.getX() - x) <= range && Math.abs(head.getZ() - z) <= range) {
					into.accept(head);
				}
			}
		}
	}

	@Override
	public boolean stillAt(int x, int z) {
		return false;
	}
}
