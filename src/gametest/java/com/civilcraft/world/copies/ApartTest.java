package com.civilcraft.world.copies;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.List;
import net.fabricmc.fabric.api.gametest.v1.GameTest;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTestHelper;

/** No two places of a copy stand on the same ground, or what is built second cuts through the first and its chests are gone. */
public class ApartTest {
	private static final int FAR = 2000;

	@GameTest(maxTicks = 100_000)
	public void placesInACopyStandApart(GameTestHelper helper) {
		Deque<Copy> left = new ArrayDeque<>(Copies.all());
		List<String> meet = new ArrayList<>();
		int[] places = {0};
		helper.onEachTick(() -> {
			Copy copy = left.poll();
			if (copy == null) {
				System.out.println("[apart] " + places[0] + " places looked at, " + meet.size() + " pairs meet");
				helper.assertTrue(meet.isEmpty(), meet.size() + " pairs of places meet, such as " + (meet.isEmpty() ? "" : meet.getFirst()));
				helper.succeed();
				return;
			}
			CopySites sites = CopyWorlds.sites(copy);
			BlockPos in = sites.arrival();
			List<CopySites.Placed> all = sites.near(in.getX(), in.getZ(), FAR);
			places[0] += all.size();
			int before = meet.size();
			for (int i = 0; i < all.size(); i++) {
				for (int j = i + 1; j < all.size(); j++) {
					CopySites.Placed a = all.get(i), b = all.get(j);
					if (a.x() < b.x() + b.width() && b.x() < a.x() + a.width() && a.z() < b.z() + b.depth() && b.z() < a.z() + a.depth()
						&& a.y() < b.y() + b.spec().sizeY() && b.y() < a.y() + a.spec().sizeY()) {
						meet.add(copy.label + " " + a.spec().id() + " " + a.x() + "," + a.z() + " and " + b.spec().id() + " " + b.x() + "," + b.z());
					}
				}
			}
			if (meet.size() > before) {
				System.out.println("[apart] " + copy.label + ": " + (meet.size() - before) + " of " + all.size() + ": " + meet.subList(before, Math.min(meet.size(), before + 4)));
			}
		});
	}
}
