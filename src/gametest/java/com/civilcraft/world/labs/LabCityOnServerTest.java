package com.civilcraft.world.labs;

import com.civilcraft.world.capitol.Capitol;
import com.civilcraft.world.structure.PlacedSite;
import com.civilcraft.world.structure.StructureSpec;
import com.civilcraft.world.structure.Structures;
import java.util.List;
import net.fabricmc.fabric.api.gametest.v1.GameTest;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.state.BlockState;

/** A lab city goes up whole on ground nobody is near: every building, what stands in its street and the doorway in its ring hall. */
public class LabCityOnServerTest {
	@GameTest(maxTicks = 4000)
	public void aWholeCityStands(GameTestHelper helper) {
		ServerLevel level = helper.getLevel();
		long found = 4;
		while (!CityPlan.hasHall(found)) {
			found++;
		}
		long seed = found;
		BlockPos capitol = Capitol.center();
		LabCities.City city = LabCities.raise(level, seed, capitol.getX() + 14_000, capitol.getZ() - 14_000);
		helper.succeedWhen(() -> {
			helper.assertTrue(city.built, "the city is still at stage " + city.stage + ", piece " + city.next);
			helper.assertTrue(city.door != null, "its ring hall has no doorway");
			CityPlan.City plan = CityPlan.layout(seed);
			List<PlacedSite> sites = Structures.sites();
			for (CityPlan.Placed piece : plan.pieces()) {
				helper.assertTrue(sites.stream().anyMatch(site -> site.spec.equals(piece.spec()) && site.x == city.x + piece.x() && site.z == city.z + piece.z()), piece.spec() + " is missing");
			}
			for (CityPlan.Placed thing : plan.street()) {
				helper.assertTrue(stands(level, city, thing), thing.spec() + " is missing at " + thing.x() + " " + thing.z());
			}
			int road = city.levels[plan.piece(CityPlan.SQUARE).terrace()];
			helper.assertTrue(level.getBlockState(new BlockPos(city.x, road, city.z)).isSolid(), "there is a hole in the middle of the city");
		});
	}

	/** Whether every solid block of something in the street is where its drawing has it. */
	private static boolean stands(ServerLevel level, LabCities.City city, CityPlan.Placed thing) {
		StructureSpec spec = StructureSpec.load(thing.spec());
		int floor = city.levels[thing.terrace()] + 1;
		for (int x = 0; x < spec.sizeX(); x++) {
			for (int y = 0; y < spec.sizeY(); y++) {
				for (int z = 0; z < spec.sizeZ(); z++) {
					BlockState drawn = spec.state(x, y, z);
					if (drawn == null || drawn.isAir()) {
						continue;
					}
					int[] at = com.civilcraft.world.structure.Placer.turn(spec, thing.rotation(), x, z);
					if (!level.getBlockState(new BlockPos(city.x + thing.x() + at[0], floor + y, city.z + thing.z() + at[1])).is(drawn.getBlock())) {
						return false;
					}
				}
			}
		}
		return true;
	}
}
