package com.civilcraft.items.ability.campus;

import com.civilcraft.items.AbilityContext;
import com.civilcraft.items.CustomItems;
import com.civilcraft.items.ability.Act;
import com.civilcraft.items.ability.Site;
import java.util.List;
import java.util.Map;
import net.fabricmc.fabric.api.gametest.v1.GameTest;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.entity.Display;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Input;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.CropBlock;
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.FarmlandBlock;
import net.minecraft.world.level.block.LadderBlock;
import net.minecraft.world.level.block.SlabBlock;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.entity.ChestBlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;
import net.minecraft.world.level.block.state.properties.Half;
import net.minecraft.world.level.block.state.properties.SlabType;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/** The finds of the lab cities without a client: what they do to the world, what they leave as it was and what they refuse. */
public class CampusTest {
	private static final Input FORWARD = new Input(true, false, false, false, false, false, false);

	@GameTest(maxTicks = 600)
	public void theScrewdriverTurnsWhatStandsAlone(GameTestHelper helper) {
		Site site = new Site(helper, "campus-screws");
		site.hold(Campus.SCREWDRIVER);
		BlockPos pos = site.at(0, 1, 2);
		site.level.setBlock(pos, Blocks.OAK_STAIRS.defaultBlockState().setValue(StairBlock.FACING, Direction.NORTH), 3);
		site.look(pos, Direction.NORTH);
		site.check(site.use(Campus::turn, AbilityContext.block(pos)) && site.level.getBlockState(pos).getValue(StairBlock.FACING) == Direction.EAST, "The stairs did not turn");
		site.check(site.use(Campus::turnOver, AbilityContext.block(pos)) && site.level.getBlockState(pos).getValue(StairBlock.HALF) == Half.TOP, "The stairs did not turn over");
		site.check(site.level.getBlockState(pos).getValue(StairBlock.FACING) == Direction.EAST, "Turning them over turned them round as well");

		site.level.setBlock(pos, Blocks.OAK_LOG.defaultBlockState(), 3);
		site.check(site.use(Campus::turnOver, AbilityContext.block(pos)) && site.level.getBlockState(pos).getValue(BlockStateProperties.AXIS) == Direction.Axis.X, "The log did not lie down");

		site.level.setBlock(pos, Blocks.CHEST.defaultBlockState(), 3);
		((ChestBlockEntity) site.level.getBlockEntity(pos)).setItem(4, new ItemStack(Items.DIAMOND, 9));
		site.check(site.use(Campus::turn, AbilityContext.block(pos)) && site.level.getBlockEntity(pos) instanceof ChestBlockEntity chest && chest.getItem(4).getCount() == 9, "The chest lost what was in it");

		// Nothing that hangs on something else and nothing that cannot be broken.
		site.level.setBlock(pos, Blocks.BEDROCK.defaultBlockState(), 3);
		site.check(!site.use(Campus::turn, AbilityContext.block(pos)), "It turned bedrock");
		site.level.setBlock(pos.south(), Blocks.STONE.defaultBlockState(), 3);
		BlockState ladder = Blocks.LADDER.defaultBlockState().setValue(LadderBlock.FACING, Direction.NORTH);
		site.level.setBlock(pos, ladder, 3);
		site.look(pos, Direction.SOUTH);
		site.check(!site.use(Campus::turn, AbilityContext.block(pos)) && site.level.getBlockState(pos) == ladder, "It turned a ladder off its wall");
		site.done();
	}

	@GameTest(maxTicks = 900)
	public void thePaperBuildsItAgainOutOfTheBag(GameTestHelper helper) {
		Site site = new Site(helper, "campus-paper");
		site.ground(-14, 14, -8, 14);
		// A small porch: a wall with a door in it, a double slab, a stair and a log on its side.
		BlockPos first = site.at(-2, 1, 3);
		site.level.setBlock(first, Blocks.STONE_BRICKS.defaultBlockState(), 3);
		site.level.setBlock(first.above(), Blocks.STONE_BRICKS.defaultBlockState(), 3);
		BlockState door = Blocks.OAK_DOOR.defaultBlockState().setValue(DoorBlock.FACING, Direction.SOUTH);
		site.level.setBlock(first.east(), door, 2);
		site.level.setBlock(first.east().above(), door.setValue(DoorBlock.HALF, DoubleBlockHalf.UPPER), 2);
		site.level.setBlock(first.east(2), Blocks.STONE_BRICK_SLAB.defaultBlockState().setValue(SlabBlock.TYPE, SlabType.DOUBLE), 3);
		site.level.setBlock(first.east(2).above(), Blocks.OAK_STAIRS.defaultBlockState().setValue(StairBlock.FACING, Direction.WEST), 3);
		site.level.setBlock(first.south(), Blocks.OAK_LOG.defaultBlockState().setValue(BlockStateProperties.AXIS, Direction.Axis.X), 3);
		Pattern copied = Pattern.of(site.level, first, first.offset(2, 1, 1), Direction.SOUTH);
		site.check(copied.blocks().size() == 7, "The paper took " + copied.blocks().size() + " blocks");

		ItemStack paper = site.hold(Campus.CARBON);
		com.civilcraft.items.ItemData.editExtra(paper, copied::write);
		Pattern read = Pattern.read(site.level, com.civilcraft.items.ItemData.of(paper).extra());
		site.check(copied.equals(read), "The sheet does not say what was written on it: " + read);

		// Looking the other way it goes up turned half round, from the corner that was clicked.
		BlockPos corner = site.at(3, 1, -4);
		Map<BlockPos, BlockState> wanted = read.at(corner, Direction.NORTH);
		site.check(wanted.get(corner.west(2).above()).getValue(StairBlock.FACING) == Direction.EAST, "The stair did not turn with the rest");
		site.player.setYRot(180);
		site.player.setYHeadRot(180);
		site.look(corner.below(), Direction.UP);
		site.check(site.player.getDirection() == Direction.NORTH && site.use(Campus::copy, AbilityContext.NONE), "The faint copy did not go up");
		site.look(corner, Direction.SOUTH);
		site.check(!site.use(Campus::copy, AbilityContext.NONE), "It built out of an empty bag");
		var bag = site.player.getInventory();
		bag.setItem(10, new ItemStack(Items.STONE_BRICKS, 5));
		bag.setItem(11, new ItemStack(Items.OAK_DOOR, 2));
		bag.setItem(12, new ItemStack(Items.STONE_BRICK_SLAB, 5));
		bag.setItem(13, new ItemStack(Items.OAK_STAIRS, 5));
		bag.setItem(14, new ItemStack(Items.OAK_LOG, 5));
		site.check(site.use(Campus::copy, AbilityContext.NONE), "It built nothing");
		site.later(14, () -> {
			wanted.forEach((pos, state) -> site.check(Pattern.stands(site.level.getBlockState(pos), state), "At " + pos.subtract(corner) + " stands " + site.level.getBlockState(pos) + " and not " + state));
			site.check(bag.getItem(10).getCount() == 3 && bag.getItem(11).getCount() == 1 && bag.getItem(12).getCount() == 3 && bag.getItem(13).getCount() == 4 && bag.getItem(14).getCount() == 4,
				"The bag paid " + bag.getItem(10) + ", " + bag.getItem(11) + ", " + bag.getItem(12) + ", " + bag.getItem(13) + ", " + bag.getItem(14));
			for (BlockPos pos : wanted.keySet()) {
				site.level.setBlock(pos, Blocks.AIR.defaultBlockState(), 2 | 16);
			}
			site.done();
		});
	}

	@GameTest(maxTicks = 600)
	public void theCanWatersAFieldAndRunsOut(GameTestHelper helper) {
		Site site = new Site(helper, "campus-can");
		for (int x = -2; x <= 2; x++) {
			for (int z = 2; z <= 6; z++) {
				site.level.setBlock(site.at(x, 0, z), Blocks.FARMLAND.defaultBlockState(), 2);
				site.level.setBlock(site.at(x, 1, z), Blocks.WHEAT.defaultBlockState(), 2);
			}
		}
		// It is never day in the End.
		site.level.setBlock(site.at(0, 3, 4), Blocks.GLOWSTONE.defaultBlockState(), 3);
		ItemStack can = site.hold(Campus.CAN);
		BlockPos middle = site.at(0, 0, 4);
		site.look(middle, Direction.UP);
		site.check(!site.use(Campus::water, AbilityContext.NONE), "It poured out of an empty can");
		site.level.setBlock(site.at(0, 1, 1), Blocks.WATER_CAULDRON.defaultBlockState(), 3);
		site.look(site.at(0, 1, 1), Direction.UP);
		site.check(site.use(Campus::water, AbilityContext.NONE) && LeakyCan.left(can) == LeakyCan.FULL, "It did not fill");
		site.level.setBlock(site.at(0, 1, 1), Blocks.AIR.defaultBlockState(), 3);
		site.level.setBlock(site.at(2, 1, 7), Blocks.STONE.defaultBlockState(), 3);
		site.look(middle, Direction.UP);
		site.later(20, () -> {
			for (int i = 0; i < LeakyCan.FULL; i++) {
				site.check(site.use(Campus::water, AbilityContext.NONE), "It stopped after " + i);
			}
			site.check(LeakyCan.left(can) == 0 && !site.use(Campus::water, AbilityContext.NONE), "It still pours");
			int grown = 0;
			for (int x = -2; x <= 2; x++) {
				for (int z = 2; z <= 6; z++) {
					site.check(site.level.getBlockState(site.at(x, 0, z)).getValue(FarmlandBlock.MOISTURE) == FarmlandBlock.MAX_MOISTURE, "It is dry at " + x + " " + z);
					grown += site.level.getBlockState(site.at(x, 1, z)).getValue(CropBlock.AGE);
				}
			}
			site.check(grown > 40, "A whole can grew " + grown + " steps on 25 plants");
			site.done();
		});
	}

	@GameTest(maxTicks = 600)
	public void theRecorderLeavesTheCirclesOut(GameTestHelper helper) {
		ChartRecorder.Track track = new ChartRecorder.Track(helper.getLevel());
		// Forty blocks ahead, once round a square of forty and on for another forty.
		Vec3 at = Vec3.ZERO;
		for (Vec3 way : List.of(new Vec3(1, 0, 0), new Vec3(0, 0, 1), new Vec3(1, 0, 0), new Vec3(0, 0, -1), new Vec3(-1, 0, 0), new Vec3(0, 0, -1))) {
			for (int i = 0; i < 40; i++) {
				at = at.add(way);
				track.note(at);
			}
		}
		// It comes back to where it was after the first forty, so what lies between is not on the way home.
		helper.assertTrue(track.back(at) > 70 && track.back(at) < 95, "The way back is " + track.back(at) + " blocks");
		for (int i = 0; i < 40; i++) {
			at = at.add(0, 0, 1);
			track.note(at);
		}
		helper.assertTrue(track.back(at) > 30 && track.back(at) < 50, "After going back a way it is " + track.back(at) + " blocks");
		track.note(at.add(300, 0, 0));
		helper.assertTrue(track.back(at.add(300, 0, 0)) == 0, "A doorway did not start a new sheet");
		helper.succeed();
	}

	@GameTest(maxTicks = 600)
	public void theStethoscopeHearsWhatIsBehindAWall(GameTestHelper helper) {
		Site site = new Site(helper, "campus-listen");
		site.awake(() -> {
			for (BlockPos pos : BlockPos.betweenClosed(site.at(-3, 1, 3), site.at(3, 5, 11))) {
				site.level.setBlock(pos, Blocks.STONE.defaultBlockState(), 2);
			}
			for (BlockPos pos : BlockPos.betweenClosed(site.at(-1, 2, 6), site.at(1, 3, 8))) {
				site.level.setBlock(pos, Blocks.AIR.defaultBlockState(), 2);
			}
			BlockPos wall = site.at(0, 2, 3);
			Stethoscope.Heard quiet = Stethoscope.through(site.level, wall, Direction.SOUTH);
			site.check(quiet.wall() == 3 && quiet.room() == 18 && quiet.hearts() == 0 && !quiet.lid() && !quiet.water() && !quiet.lava(), "An empty room sounds like " + quiet);
			site.level.setBlock(site.at(1, 1, 8), Blocks.CHEST.defaultBlockState(), 2);
			site.level.setBlock(site.at(-1, 1, 6), Blocks.SPAWNER.defaultBlockState(), 2);
			site.mob(EntityTypes.PIG, 0, 7).snapTo(site.at(0, 2, 7).getX() + 0.5, site.at(0, 2, 7).getY(), site.at(0, 2, 7).getZ() + 0.5);
			Stethoscope.Heard full = Stethoscope.through(site.level, wall, Direction.SOUTH);
			site.check(full.hearts() == 1 && full.lid() && full.cage(), "A pig, a chest and a cage sound like " + full + ", " + Stethoscope.words(full));
			site.level.setBlock(site.at(0, 2, 4), Blocks.LAVA.defaultBlockState(), 2);
			Stethoscope.Heard hot = Stethoscope.through(site.level, wall, Direction.SOUTH);
			site.check(hot.wall() == 1 && hot.lava() && hot.room() == 0, "Lava sounds like " + hot);
			site.level.setBlock(site.at(0, 2, 4), Blocks.STONE.defaultBlockState(), 2);
			site.hold(Campus.LISTENS);
			site.look(wall, Direction.NORTH);
			site.check(site.use(Campus::listen, AbilityContext.block(wall)), "It would not listen");
			site.done();
		});
	}

	@GameTest(maxTicks = 600)
	public void theWeightTheTorchAndTheSlippersLeaveNothingBehind(GameTestHelper helper) {
		Site site = new Site(helper, "campus-carried");
		double fall = site.player.getAttributeValue(Attributes.GRAVITY), firm = site.player.getAttributeValue(Attributes.KNOCKBACK_RESISTANCE);
		site.player.setItemSlot(EquipmentSlot.OFFHAND, CustomItems.stack(Campus.WEIGHT, 1));
		LongWeight.hang(site.player);
		site.check(site.player.getAttributeValue(Attributes.KNOCKBACK_RESISTANCE) >= 1 && site.player.getAttributeValue(Attributes.GRAVITY) == fall, "On land it does something else");
		for (BlockPos pos : BlockPos.betweenClosed(site.at(-1, 1, -1), site.at(1, 3, 1))) {
			site.level.setBlock(pos, Blocks.WATER.defaultBlockState(), 2 | 16);
		}
		site.later(5, () -> {
			site.player.baseTick();
			LongWeight.hang(site.player);
			site.check(site.player.isInWater() && site.player.getAttributeValue(Attributes.GRAVITY) > fall * 5 && site.player.getAttributeValue(Attributes.WATER_MOVEMENT_EFFICIENCY) >= 1, "It does not pull anybody down");
			site.player.setItemSlot(EquipmentSlot.OFFHAND, ItemStack.EMPTY);
			LongWeight.hang(site.player);
			site.check(site.player.getAttributeValue(Attributes.GRAVITY) == fall && site.player.getAttributeValue(Attributes.KNOCKBACK_RESISTANCE) == firm, "Its pull stayed behind");

			site.hold(Campus.TORCH);
			WindUpTorch.follow(site.player);
			site.check(BlockPos.betweenClosedStream(new AABB(site.player.blockPosition()).inflate(3)).noneMatch(pos -> site.level.getBlockState(pos).is(Blocks.LIGHT)), "The torch put a light in the world");
			site.player.setItemSlot(EquipmentSlot.MAINHAND, ItemStack.EMPTY);
			WindUpTorch.follow(site.player);

			double seen = site.player.getVisibilityPercent(site.level, null);
			site.player.getInventory().setItem(20, CustomItems.stack(Campus.SLIPPERS, 1));
			Slippers.look(site.level.getServer());
			site.check(Math.abs(site.player.getVisibilityPercent(site.level, null) - seen * Slippers.SEEN) < 1e-6, "They are noticed from as far as ever");
			site.player.getInventory().setItem(20, ItemStack.EMPTY);
			Slippers.look(site.level.getServer());
			site.check(site.player.getVisibilityPercent(site.level, null) == seen, "They are still on tiptoe");
			for (BlockPos pos : BlockPos.betweenClosed(site.at(-2, 1, -2), site.at(2, 4, 2))) {
				site.level.setBlock(pos, Blocks.AIR.defaultBlockState(), 2 | 16);
			}
			site.done();
		});
	}

	@GameTest(maxTicks = 900)
	public void theTrayGoesDownAHill(GameTestHelper helper) {
		Site site = new Site(helper, "campus-tray");
		// Ten steps down, two blocks to each, and a flat piece at the end.
		for (int z = 3; z <= 28; z++) {
			for (int x = -3; x <= 3; x++) {
				site.level.setBlock(site.at(x, -Math.min(10, (z - 1) / 2), z), Blocks.SNOW_BLOCK.defaultBlockState(), 2);
				site.level.setBlock(site.at(x, 0, Math.min(z, 12)), z <= 12 ? Blocks.AIR.defaultBlockState() : site.level.getBlockState(site.at(x, 0, 12)), 2 | 16);
			}
		}
		site.awake(() -> {
			site.hold(Campus.TRAY);
			double from = site.player.getY();
			site.check(site.use(Campus::slide, AbilityContext.NONE) && site.player.isPassenger(), "Nobody sat down");
			site.each(() -> {
				Tray tray = Act.of(site.player, Tray.class);
				if (tray != null) {
					return;
				}
				site.each(null);
				double down = from - site.player.getY(), along = site.player.getZ() - site.floor.getZ();
				site.check(!site.player.isPassenger() && down > 7 && along > 18, "It went down " + down + " and along " + along + ", " + site.player());
				site.check(site.level.getEntitiesOfClass(Display.class, new AABB(site.floor).inflate(40)).isEmpty(), "The tray is still there");
				for (BlockPos pos : BlockPos.betweenClosed(site.at(-3, -11, 3), site.at(3, 0, 28))) {
					site.level.setBlock(pos, Blocks.AIR.defaultBlockState(), 2 | 16);
				}
				site.done();
			});
		});
	}

	@GameTest(maxTicks = 900)
	public void theCartDrivesAndStopsAtAWall(GameTestHelper helper) {
		Site site = new Site(helper, "campus-cart");
		site.ground(-4, 4, 0, 29);
		for (int x = -4; x <= 4; x++) {
			site.level.setBlock(site.at(x, 1, 10), Blocks.STONE_SLAB.defaultBlockState(), 2);
			for (int y = 1; y <= 3; y++) {
				site.level.setBlock(site.at(x, y, 26), Blocks.STONE.defaultBlockState(), 2);
			}
		}
		site.awake(() -> {
			site.hold(Campus.CART);
			site.check(site.use(Campus::drive, AbilityContext.NONE) && site.player.isPassenger(), "Nobody got in");
			site.later(10, () -> {
				Cart cart = Act.of(site.player, Cart.class);
				site.check(cart != null && cart.speed == 0, "It drives off by itself");
				site.player.setLastClientInput(FORWARD);
			});
			site.later(110, () -> {
				Cart cart = Act.of(site.player, Cart.class);
				double along = site.player.getZ() - site.floor.getZ();
				site.check(cart != null && along > 22 && along < 26 && Math.abs(cart.speed) < 0.1, "After five seconds it is at " + along + ", " + site.player());
				site.player.setLastClientInput(Input.EMPTY);
				site.player.stopRiding();
			});
			site.later(114, () -> {
				site.check(Act.of(site.player, Cart.class) == null && !site.player.isPassenger(), "The cart waits for nobody");
				site.check(site.level.getEntitiesOfClass(Display.class, new AABB(site.floor).inflate(40)).isEmpty(), "The cart is still there");
				site.done();
			});
		});
	}
}
