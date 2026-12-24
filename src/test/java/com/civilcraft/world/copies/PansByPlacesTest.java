package com.civilcraft.world.copies;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.items.TestItems;
import com.civilcraft.items.content.ItemContent;
import com.civilcraft.world.copies.land.Column;
import com.civilcraft.world.copies.land.Land;
import com.civilcraft.world.copies.piece.SetPiece;
import com.civilcraft.world.structure.Placer;
import com.civilcraft.world.structure.StructureSpec;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.ChunkPos;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;

/** The clay pans of E11 beside its structures. A structure clears its own columns of whatever was there, and no water may be left standing open beside them. */
class PansByPlacesTest {
	private static final int MIN_Y = 0, HEIGHT = 256;

	@BeforeAll
	static void load() {
		TestItems.bootstrap();
		TestItems.reset();
		ItemContent.registerAll();
	}

	@AfterAll
	static void clear() {
		TestItems.reset();
	}

	/** The ground round one structure with the structure in it, a column at a time. */
	private record Ground(Land land, CopySites sites, CopySites.Placed placed, Map<Long, Column> columns, Map<Long, Banks> banks) {
		Column at(int x, int z) {
			return columns.computeIfAbsent(ChunkPos.pack(x, z), key -> {
				Column column = new Column(MIN_Y, HEIGHT);
				column.x = x;
				column.z = z;
				column.clear();
				land.column(column);
				land.pieces().forEach(piece -> piece.column(column));
				Banks worked = banks.computeIfAbsent(ChunkPos.pack(x >> 4, z >> 4), chunk -> sites.banks(new ChunkPos(x >> 4, z >> 4)));
				if (worked != null) {
					worked.accept(column);
				}
				int dx = x - placed.x(), dz = z - placed.z();
				if (dx >= 0 && dz >= 0 && dx < placed.width() && dz < placed.depth()) {
					StructureSpec spec = placed.spec();
					int[] cell = Placer.unturn(spec, placed.rotation(), dx, dz);
					int lowest = spec.lowest(cell[0], cell[1]);
					for (int y = lowest; lowest >= 0 && y < spec.sizeY(); y++) {
						column.set(placed.y() + y, spec.state(cell[0], y, cell[1]));
					}
				}
				return column;
			});
		}
	}

	@Test
	void noWaterStandsOpenBesideAPlace() {
		Copy copy = Copies.byLabel("E11");
		for (long seed : new long[] {1, 3, 5}) {
			Land land = copy.land(seed, null);
			CopySites sites = new CopySites(copy, land, seed, land::biome, CopySites.LAYOUT);
			land.stands(sites);
			BlockPos in = sites.arrival();
			List<String> open = new ArrayList<>();
			int places = 0, water = 0;
			for (CopySites.Placed placed : sites.near(in.getX(), in.getZ(), 1300)) {
				if (SetPiece.anyCovers(land.pieces(), placed.middleX(), placed.middleZ())) {
					continue;
				}
				places++;
				Ground ground = new Ground(land, sites, placed, new HashMap<>(), new HashMap<>());
				int out = Banks.REACH + 20;
				for (int x = placed.x() - out; x < placed.x() + placed.width() + out; x++) {
					for (int z = placed.z() - out; z < placed.z() + placed.depth() + out; z++) {
						Column here = ground.at(x, z);
						for (int y = MIN_Y + 1; y < MIN_Y + HEIGHT - 1; y++) {
							if (here.get(y).getFluidState().isEmpty()) {
								continue;
							}
							water++;
							for (Direction way : Direction.values()) {
								if (way != Direction.UP && ground.at(x + way.getStepX(), z + way.getStepZ()).get(y + way.getStepY()).isAir()) {
									open.add(x + " " + y + " " + z + " beside " + placed.name());
									break;
								}
							}
						}
					}
				}
			}
			System.out.println("seed " + seed + ": " + places + " places with " + water + " blocks of water round them, " + open.size() + " of them run off");
			assertEquals(List.of(), open.stream().limit(5).toList());
			assertTrue(places > 20 && water > 1000, places + " places and " + water + " blocks of water");
		}
	}
}
