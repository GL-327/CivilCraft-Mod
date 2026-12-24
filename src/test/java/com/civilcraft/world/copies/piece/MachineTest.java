package com.civilcraft.world.copies.piece;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.items.TestItems;
import com.civilcraft.items.content.ItemContent;
import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.Rigging;
import com.civilcraft.world.copies.land.Column;
import com.civilcraft.world.copies.land.Columns;
import com.civilcraft.world.copies.land.Land;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Random;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.block.state.BlockState;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;

/** The machine of F12: its size, that it touches nothing it has left behind and that somebody can climb all over it and through both wings. */
class MachineTest {
	static final int BASE = 48, MIN_Y = -64, HEIGHT = 384;

	@BeforeAll
	static void boot() {
		TestItems.bootstrap();
		TestItems.reset();
		ItemContent.registerAll();
	}

	@AfterAll
	static void clear() {
		TestItems.reset();
	}

	static Machine.Palette palette() {
		return new Machine.Palette(Blk.of("white_wool"), Blk.of("light_gray_wool"), Blk.of("gray_wool"), name -> Blk.of("smooth_quartz_slab[type=bottom]"), name -> Blk.of("smooth_quartz_slab[type=top]"),
			way -> way.climbs() ? Blk.of("tripwire[attached=true]") : Blk.of("tripwire"), way -> Blk.of("tripwire[powered=true]"), axis -> Blk.of("lightning_rod[facing=" + (axis == Direction.Axis.Y ? "up" : axis == Direction.Axis.X ? "east" : "south") + "]"),
			Blk.of("structure_void"));
	}

	static Machine machine() {
		return new Machine(0, 0, BASE, palette());
	}

	static Land land(SetPiece piece) {
		return new Land(1) {
			private final BlockState sand = Blk.of("sandstone");

			@Override
			public int surface(int x, int z) {
				return piece.surface(x, z, BASE);
			}

			@Override
			public int biome(int x, int z) {
				return 0;
			}

			@Override
			public void column(Column c) {
				c.fill(BASE - 4, BASE, sand);
			}

			@Override
			public List<SetPiece> pieces() {
				return List.of(piece);
			}
		};
	}

	/** A column in the machine's own measure: back from its middle and to its left. */
	private static BlockState[] column(Land land, int c, int s) {
		return Columns.one(land, s, -c, MIN_Y, HEIGHT);
	}

	@Test
	void itIsThreeHundredFromTipToTip() {
		assertEquals(300, 2 * MachineWings.HALF);
		Land land = land(machine().piece(c -> { }));
		int near = 0, far = 0, top = 0;
		for (int s = -Machine.WIDE; s <= Machine.WIDE; s++) {
			BlockState[] column = column(land, -8, s);
			for (int h = 50; h < 70; h++) {
				if (column[BASE + h - MIN_Y].is(Blk.of("gray_wool").getBlock())) {
					near = Math.min(near, s);
					far = Math.max(far, s);
				}
			}
		}
		for (int h = 1; h < Machine.HIGH; h++) {
			top = column(land, -12, 30)[BASE + h - MIN_Y].isAir() ? top : h;
		}
		assertTrue(far - near >= 292, "it is " + (far - near) + " wide");
		assertTrue(top > 60 && top < 80, "it is " + top + " high");
	}

	/** Nothing of it but ropes, the steps and the truck it left behind is on the sand, and between the truck and the runners there is air. */
	@Test
	void itHangsAHandsBreadthUp() {
		Land land = land(machine().piece(c -> { }));
		for (int s : new int[] {MachineFrame.RUNNER, -MachineFrame.RUNNER}) {
			BlockState[] column = column(land, -4, s);
			int h = 1;
			while (column[BASE + h - MIN_Y].isAir()) {
				h++;
			}
			assertEquals(4, h, "the plank of the truck");
			assertTrue(column[BASE + 5 - MIN_Y].isAir() && !column[BASE + 6 - MIN_Y].isAir(), "a runner is a block over it");
		}
		for (int c = -20; c <= 24; c += 4) {
			for (int s = -120; s <= 120; s += 15) {
				if (Math.abs(s) > 21) {
					BlockState[] column = column(land, c, s);
					for (int h = 1; h < 5; h++) {
						BlockState state = column[BASE + h - MIN_Y];
						assertTrue(state.isAir() || state.is(Blk.of("tripwire").getBlock()), state + " under the wing at " + c + " " + s);
					}
				}
			}
		}
	}

	@Test
	void everyColumnIsTheSameWhicheverIsAskedForFirst() {
		Land one = land(machine().piece(c -> { })), other = land(machine().piece(c -> { }));
		Random random = new Random(5);
		List<int[]> spots = new ArrayList<>();
		for (int i = 0; i < 3000; i++) {
			spots.add(new int[] {random.nextInt(390) - 195, random.nextInt(190) - 80});
		}
		List<BlockState[]> forward = spots.stream().map(spot -> Columns.one(one, spot[0], spot[1], MIN_Y, HEIGHT)).toList();
		List<Integer> order = new ArrayList<>();
		for (int i = 0; i < spots.size(); i++) {
			order.add(i);
		}
		Collections.shuffle(order, new Random(9));
		for (int i : order) {
			assertArrayEquals(forward.get(i), Columns.one(other, spots.get(i)[0], spots.get(i)[1], MIN_Y, HEIGHT));
		}
	}

	private static int inside(int foot, int c, int s) {
		return Math.floorDiv((int) Math.round(MachineWings.skin(foot, c + 0.5, s, false) * 2), 2) + 1;
	}

	/** Up the steps, over both wings, through both wings, out to the elevator, back to the rudder and up to both propellers. */
	@Test
	void somebodyCanClimbAllOverIt() {
		Machine machine = machine();
		SetPiece piece = machine.piece(c -> { });
		Stride walk = new Stride(land(piece), -165, -Machine.BEHIND, 165, Machine.AHEAD, MIN_Y, HEIGHT);
		walk.drop = 90;
		assertTrue(walk.walk(machine.at(-60, 1, MachineWorks.STEPS_S)));
		int low = MachineWings.LOW, high = low + MachineWings.GAP;
		List<String> missed = new ArrayList<>();
		for (int side = -1; side <= 1; side += 2) {
			String hand = side < 0 ? "right" : "left";
			for (int foot : new int[] {low, high}) {
				String wing = (foot == low ? "lower " : "upper ") + hand;
				for (int s : new int[] {30, 70, 110, 140}) {
					reach(walk, missed, machine.at(-8, MachineFrame.over(foot, -8, s * side), s * side), 1, "the top of the " + wing + " wing at " + s);
					if (s < 140) {
						reach(walk, missed, machine.at(-8, inside(foot, -8, s * side), s * side), 1, "the inside of the " + wing + " wing at " + s);
					}
				}
				reach(walk, missed, machine.at(19, MachineFrame.over(foot, 19, 80 * side), 80 * side), 2, "the barbs of the " + wing + " wing");
			}
			reach(walk, missed, machine.at(MachineFrame.NOSE, MachineFrame.NOSE_LOW + 3, 30 * side), 2, "the lower plane of the elevator, " + hand);
			reach(walk, missed, machine.at(MachineFrame.NOSE, MachineFrame.NOSE_HIGH + 3, 30 * side), 2, "the upper plane of the elevator, " + hand);
			reach(walk, missed, machine.at(MachineWorks.HUB_C, MachineWorks.HUB_H + 3, MachineWorks.HUB_S * side), 1, "the " + hand + " propeller");
		}
		reach(walk, missed, machine.at(MachineFrame.POST, MachineFrame.RUDDER_LOW + 3, MachineFrame.RUDDER), 2, "the rudder");
		reach(walk, missed, machine.at(0, MachineWorks.ENGINE_H + 1, MachineWorks.ENGINE_S + 4), 1, "the inside of the engine");
		reach(walk, missed, machine.at(0, MachineWorks.ENGINE_H + 10, MachineWorks.ENGINE_S), 1, "the top of the engine");
		assertNotNull(piece.zone("subject"));
		reach(walk, missed, piece.zone("subject"), 1, "where his hand was");
		for (Machine.Store store : machine.stores()) {
			reach(walk, missed, store.at(), 2, "a box of " + store.lot() + " at " + store.at().subtract(machine.at(0, 0, 0)));
		}
		assertEquals(List.of(), missed, "nobody gets to these");
		assertEquals(List.of(), walk.lost().stream().map(at -> at.subtract(machine.at(0, 0, 0)).toShortString()).toList(), "places with no way back");
	}

	private static void reach(Stride walk, List<String> missed, BlockPos at, int radius, String what) {
		if (!walk.near(at, radius)) {
			missed.add(what);
		}
	}

	/** Every line is tight: each block of it goes on from the last corner to corner, and both its ends are on something. */
	@Test
	void theWaysOfALineAreNamedForWhereTheyClimbTo() {
		assertEquals(Rigging.Way.EAST, Rigging.Way.of(1, 1, 0));
		assertEquals(Rigging.Way.EAST, Rigging.Way.of(-1, -1, 0));
		assertEquals(Rigging.Way.NORTH, Rigging.Way.of(0, 1, -1));
		assertEquals(Rigging.Way.NORTH, Rigging.Way.of(0, -1, 1));
		assertEquals(Rigging.Way.SOUTH_WEST, Rigging.Way.of(-1, 1, 1));
		assertEquals(Rigging.Way.SOUTH_WEST, Rigging.Way.of(1, -1, -1));
		assertEquals(Rigging.Way.X, Rigging.Way.of(-1, 0, 0));
		assertEquals(Rigging.Way.Y, Rigging.Way.of(0, 1, 0));
	}
}
