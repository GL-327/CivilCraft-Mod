package com.civilcraft.world.copies;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.world.copies.land.Column;
import com.civilcraft.world.copies.land.Echo;
import com.civilcraft.world.copies.land.Ground;
import com.civilcraft.world.copies.land.Land;
import com.civilcraft.world.copies.land.Noise;
import java.util.List;
import java.util.concurrent.atomic.AtomicInteger;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;
import org.junit.jupiter.api.Test;
import net.minecraft.core.BlockPos;

/**
 * Counts what the search for a copy's way in asks of its land. The kinds cannot be built here, they need the mod's blocks, so
 * the land is a stub that counts. What one question costs in a real land is for the log line to say.
 */
class OpeningCostTest {
	private static class Stub extends Land {
		final AtomicInteger surfaces = new AtomicInteger();
		final AtomicInteger biomes = new AtomicInteger();

		Stub() {
			super(7);
		}

		@Override
		public int surface(int x, int z) {
			surfaces.incrementAndGet();
			return 70 + (int) (10 * Math.sin(x / 90.0) * Math.cos(z / 70.0));
		}

		@Override
		public int biome(int x, int z) {
			biomes.incrementAndGet();
			return (int) Math.floorMod(Noise.mix(x / 200 * 31L + z / 200), 4L);
		}

		@Override
		public void column(Column c) {
		}
	}

	private static final class TestCopy extends Copy {
		TestCopy(String... specs) {
			super(Letter.E, 9, "Test", 0xffffff);
			for (String spec : specs) {
				site(spec, spec, 1);
			}
		}

		@Override
		protected void content(Kit kit) {
		}

		@Override
		public String subject() {
			return "nothing";
		}

		@Override
		public Land land(long seed, Ground original) {
			return new Stub();
		}

		@Override
		public List<String> biomes() {
			return List.of();
		}

		@Override
		public @Nullable CopyBoss boss(ServerLevel level, Vec3 centre, int participants) {
			return null;
		}

		@Override
		public String bossPlace() {
			return "";
		}

		@Override
		public String arrival() {
			return "";
		}

		@Override
		public List<String> rock() {
			return List.of("stone");
		}
	}

	private static final Copy COPY = new TestCopy();

	@Test
	void theSearchForAWayInAsksForThousandsOfSurfacesAndBiomes() {
		Stub land = new Stub();
		long start = System.nanoTime();
		CopySites sites = new CopySites(COPY, land, 99L, land::biome, CopySites.LAYOUT);
		long took = System.nanoTime() - start;
		assertNotNull(sites.arrival());
		System.out.printf("OPENCOST arrival search: %d surface calls, %d biome calls, %d us with a free land%n", land.surfaces.get(), land.biomes.get(), took / 1000);
		assertTrue(land.surfaces.get() + land.biomes.get() > 1000);
	}

	/**
	 * One height of the original world takes a tenth of a millisecond and more, so a copy made from it may only ask for so many: a few
	 * seconds' worth while it is prepared and next to nothing for a structure further out, which may be asked for in the middle of a tick.
	 */
	@Test
	void theOriginalsHeightsAreAskedForSparingly() {
		net.minecraft.SharedConstants.tryDetectVersion();
		net.minecraft.server.Bootstrap.bootStrap();
		AtomicInteger asked = new AtomicInteger();
		Ground ground = new Ground() {
			@Override
			public int height(int x, int z) {
				asked.incrementAndGet();
				return 80 + (int) (12 * Math.sin(x / 40.0) * Math.cos(z / 55.0));
			}

			@Override
			public void column(int x, int z, Column into) {
			}
		};
		Land land = new Echo(5, ground) {
			@Override
			public int surface(int x, int z) {
				return smooth(x, z);
			}

			@Override
			protected int reshape(int x, int z, int base) {
				return base;
			}

			@Override
			public int biome(int x, int z) {
				return (int) Math.floorMod(Noise.mix(x / 200 * 31L + z / 200), 4L);
			}

			@Override
			public void column(Column c) {
			}
		};
		CopySites sites = new CopySites(new TestCopy("gate_home", "gate_water", "gate_paper"), land, 99L, land::biome, CopySites.LAYOUT);
		int arrival = asked.getAndSet(0);
		sites.find();
		int find = asked.getAndSet(0);
		int cells = sites.near(sites.arrival().getX() + 6000, sites.arrival().getZ(), 900).size(), far = asked.get();
		System.out.printf("OPENCOST heights of the original: %d for the way in, %d for the subject, the post and the thin point, %d for %d structures%n", arrival, find, far, cells);
		assertTrue(arrival < 9000, arrival + " for the way in");
		assertTrue(find < 9000, find + " for what is found once");
		assertTrue(far < 260 * 81, far + " for the structures of 81 cells");
	}

	@Test
	void nobodyStepsOutIntoAPit() {
		// Square pits all over a plain, forty wide with sixty between them.
		Stub land = new Stub() {
			@Override
			public int surface(int x, int z) {
				return Math.floorMod(x, 100) < 40 && Math.floorMod(z, 100) < 40 ? 80 : 94;
			}
		};
		for (long seed = 1; seed <= 12; seed++) {
			BlockPos arrival = new CopySites(COPY, land, seed, land::biome, CopySites.LAYOUT).arrival();
			for (int dx = -20; dx <= 20; dx += 5) {
				for (int dz = -20; dz <= 20; dz += 5) {
					assertEquals(94, land.surface(arrival.getX() + dx, arrival.getZ() + dz), "the land round " + arrival.toShortString());
				}
			}
		}
	}
}
