package com.civilcraft.items.ability.finds;

import com.civilcraft.economy.shop.Selling;
import com.civilcraft.items.AbilityContext;
import com.civilcraft.items.CustomItems;
import com.civilcraft.items.ability.Act;
import com.civilcraft.items.ability.Site;
import com.civilcraft.mobs.Mobs;
import com.civilcraft.world.protect.Protection.Action;
import com.civilcraft.world.protect.Protection.Query;
import com.civilcraft.world.protect.Protection;
import java.util.List;
import java.util.Set;
import java.util.UUID;
import net.fabricmc.fabric.api.gametest.v1.GameTest;
import net.minecraft.commands.arguments.EntityAnchorArgument;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.network.chat.ClickEvent;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.ExperienceOrb;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.animal.cow.Cow;
import net.minecraft.world.entity.animal.wolf.Wolf;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.DyeColor;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.crafting.RecipeType;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.ChestBlock;
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.LightBlock;
import net.minecraft.world.level.block.entity.BarrelBlockEntity;
import net.minecraft.world.level.block.entity.ChestBlockEntity;
import net.minecraft.world.level.block.entity.FurnaceBlockEntity;
import net.minecraft.world.level.block.entity.SignBlockEntity;
import net.minecraft.world.level.block.entity.SignText;
import net.minecraft.world.level.block.state.properties.ChestType;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;
import net.minecraft.world.phys.AABB;

/** The finds of the server world without a client: what they do to the world, what they leave as it was and what they refuse. */
public class FindsTest {
	private static final int HIGH = 180;
	@GameTest(maxTicks = 600)
	public void theSpanCrossesAndLeavesNothingBehind(GameTestHelper helper) {
		Site site = new Site(helper, "finds-span");
		// A wall on the far side of eight blocks of nothing and a puddle on the way.
		site.ground(-4, 4, 21, 23);
		for (int x = -1; x <= 1; x++) {
			site.level.setBlock(site.at(x, 0, 14), Blocks.WATER.defaultBlockState(), 2);
			site.level.setBlock(site.at(x, -1, 14), Blocks.STONE.defaultBlockState(), 2);
		}
		site.player.teleportTo(site.level, site.floor.getX() + 0.5, HIGH + 1, site.floor.getZ() + 12.5, Set.of(), 0, 0, true);
		site.hold(Finds.SPAN);
		site.check(site.use(Finds::span, AbilityContext.NONE), "It was not laid");
		site.later(30, () -> {
			for (int z = 13; z <= 20; z++) {
				site.check(site.level.getBlockState(site.at(0, 0, z)).getBlock() instanceof net.minecraft.world.level.block.SlabBlock, "There is no board at " + z);
			}
			site.check(site.level.getBlockState(site.at(0, 0, 22)).is(Blocks.STONE), "It went into the far side");
			site.check(Protection.evaluate(Query.block(Action.BREAK, site.player, site.at(0, 0, 16))).denied(), "A board can be broken off");
			site.check(!Protection.allowsExplosion(site.level, site.at(0, 0, 16)), "A board can be blown up");
			Act.of(site.player, Span.class).finish(false);
			for (int z = 13; z <= 20; z++) {
				site.check(z == 14 ? site.level.getBlockState(site.at(0, 0, z)).is(Blocks.WATER) : site.level.getBlockState(site.at(0, 0, z)).isAir(), "It left something at " + z);
			}
			site.check(!Protection.evaluate(Query.block(Action.BREAK, site.player, site.at(0, 0, 16))).denied(), "The place is still kept");
			site.level.setBlock(site.at(0, -1, 14), Blocks.AIR.defaultBlockState(), 2);
			site.done();
		});
	}

	@GameTest(maxTicks = 600)
	public void theJarTakesAnAnimalAndGivesItBackWhole(GameTestHelper helper) {
		Site site = new Site(helper, "finds-jar");
		site.awake(() -> jar(site));
	}

	private static void jar(Site site) {
		Cow cow = EntityTypes.COW.create(site.level, EntitySpawnReason.COMMAND);
		cow.snapTo(site.floor.getX() + 2.5, HIGH + 1, site.floor.getZ() + 2.5, 0, 0);
		cow.setCustomName(Component.literal("Ennis"));
		cow.setBaby(true);
		site.level.addFreshEntity(cow);
		Mob zombie = site.mob(EntityTypes.ZOMBIE, -3, 3);
		Wolf wolf = site.mob(EntityTypes.WOLF, 3, -3);
		wolf.setTame(true, false);
		wolf.setOwnerReference(net.minecraft.world.entity.EntityReference.of(UUID.randomUUID()));
		ItemStack jar = site.hold(Finds.JAR);
		site.check(!site.use(Finds::jar, AbilityContext.entity(zombie, 0)) && zombie.isAlive(), "It took a zombie");
		site.check(!site.use(Finds::jar, AbilityContext.entity(wolf, 0)) && wolf.isAlive(), "It took somebody else's wolf");
		site.check(site.use(Finds::jar, AbilityContext.entity(cow, 0)), "It did not take the cow");
		site.check(cow.isRemoved() && "Ennis".equals(AnimalJar.inside(jar)), "The cow is not in the jar: " + AnimalJar.inside(jar));
		site.look(site.at(0, 0, 3), Direction.UP);
		site.check(site.use(Finds::jar, AbilityContext.NONE), "It did not let the cow out");
		List<Cow> out = site.level.getEntitiesOfClass(Cow.class, new AABB(site.floor).inflate(8));
		site.check(out.size() == 1 && out.getFirst().isBaby() && "Ennis".equals(Mobs.plainName(out.getFirst())), "Not the same cow came out: " + out);
		site.check(AnimalJar.inside(jar) == null && !site.use(Finds::jar, AbilityContext.NONE), "The jar still holds it");
		site.done();
	}

	@GameTest(maxTicks = 600)
	public void theStrapMovesAChestWithEverythingInIt(GameTestHelper helper) {
		Site site = new Site(helper, "finds-strap");
		BlockPos from = site.at(0, 1, 3), half = site.at(1, 1, 3), to = site.at(-2, 1, 2);
		site.level.setBlock(from, Blocks.CHEST.defaultBlockState().setValue(ChestBlock.FACING, Direction.NORTH).setValue(ChestBlock.TYPE, ChestType.RIGHT), 3);
		site.level.setBlock(half, Blocks.CHEST.defaultBlockState().setValue(ChestBlock.FACING, Direction.NORTH).setValue(ChestBlock.TYPE, ChestType.LEFT), 3);
		((ChestBlockEntity) site.level.getBlockEntity(from)).setItem(5, new ItemStack(Items.DIAMOND, 33));
		((ChestBlockEntity) site.level.getBlockEntity(half)).setItem(2, new ItemStack(Items.DIRT, 7));
		ItemStack strap = site.hold(Finds.STRAP);
		site.check(site.use(Finds::lift, AbilityContext.block(from)), "It was not lifted");
		site.check(site.level.getBlockState(from).isAir() && Strap.loaded(strap), "The chest is still there");
		site.check(site.level.getBlockEntity(half) instanceof ChestBlockEntity other && other.getItem(2).getCount() == 7, "The other half lost what it held");
		site.check(site.level.getEntitiesOfClass(ItemEntity.class, new AABB(from).inflate(6)).isEmpty(), "Something fell out");
		site.look(to.below(), Direction.UP);
		site.check(site.use(Finds::lift, AbilityContext.NONE), "It was not set down");
		site.check(site.level.getBlockEntity(to) instanceof ChestBlockEntity chest && chest.getItem(5).is(Items.DIAMOND) && chest.getItem(5).getCount() == 33, "The diamonds are gone");
		site.check(!Strap.loaded(strap), "The strap still holds the chest");

		// A furnace takes the experience it has saved up along and does not pay it out on the way.
		BlockPos oven = site.at(3, 1, 1);
		site.level.setBlock(oven, Blocks.FURNACE.defaultBlockState(), 3);
		FurnaceBlockEntity fire = (FurnaceBlockEntity) site.level.getBlockEntity(oven);
		site.level.getServer().getRecipeManager().getRecipes().stream().filter(recipe -> recipe.value().getType() == RecipeType.SMELTING).findFirst().ifPresent(recipe -> {
			for (int i = 0; i < 64; i++) {
				fire.setRecipeUsed(recipe);
			}
		});
		site.check(site.use(Finds::lift, AbilityContext.block(oven)), "The furnace was not lifted");
		site.check(site.level.getEntitiesOfClass(ExperienceOrb.class, new AABB(oven).inflate(6)).isEmpty(), "Lifting a furnace paid out its experience");
		site.look(oven.below(), Direction.UP);
		site.check(site.use(Finds::lift, AbilityContext.NONE), "The furnace was not set down");
		site.level.setBlock(oven, Blocks.AIR.defaultBlockState(), 2 | 256);

		// One loaded strap inside another would never end.
		site.level.setBlock(from, Blocks.BARREL.defaultBlockState(), 3);
		site.use(Finds::lift, AbilityContext.block(to));
		((BarrelBlockEntity) site.level.getBlockEntity(from)).setItem(0, strap.copy());
		site.hold(Finds.STRAP);
		site.check(!site.use(Finds::lift, AbilityContext.block(from)) && site.level.getBlockState(from).is(Blocks.BARREL), "It took a barrel with a loaded strap in it");
		site.done();
	}

	@GameTest(maxTicks = 600)
	public void theBellBringsTwins(GameTestHelper helper) {
		Site site = new Site(helper, "finds-bell");
		site.awake(() -> bell(site));
	}

	private static void bell(Site site) {
		Cow one = site.mob(EntityTypes.COW, 2, 2), two = site.mob(EntityTypes.COW, 3, 2);
		one.setInLove(site.player);
		two.setInLove(site.player);
		one.spawnChildFromBreeding(site.level, two);
		site.check(calves(site) == 1, "Without the bell there were " + calves(site));
		site.player.getInventory().setItem(20, CustomItems.stack(Finds.TWIN, 1));
		one.setAge(0);
		two.setAge(0);
		one.setInLove(site.player);
		two.setInLove(site.player);
		one.spawnChildFromBreeding(site.level, two);
		site.check(calves(site) == 3, "With the bell there were " + (calves(site) - 1));
		site.done();
	}

	private static long calves(Site site) {
		return site.level.getEntitiesOfClass(Cow.class, new AABB(site.floor).inflate(10)).stream().filter(Cow::isBaby).count();
	}

	@GameTest(maxTicks = 600)
	public void theNoticeClosesAPlaceUntilItIsTakenDown(GameTestHelper helper) {
		Site site = new Site(helper, "finds-notice");
		site.hold(Finds.NOTICE);
		site.look(site.at(0, 0, 2), Direction.UP);
		site.check(Protection.allowsSpawn(site.level, site.at(0, 1, 20)), "It is closed before there is a notice");
		site.check(site.use(Finds::post, AbilityContext.NONE), "It was not put up");
		site.check(!Protection.allowsSpawn(site.level, site.at(0, 1, 20)) && Protection.allowsSpawn(site.level, site.at(0, 1, 50)), "It closes the wrong ground");
		site.check(site.use(Finds::post, AbilityContext.NONE), "It was not taken down");
		site.check(Protection.allowsSpawn(site.level, site.at(0, 1, 20)), "It is still closed");
		site.done();
	}

	@GameTest(maxTicks = 600)
	public void theStampPrintsTheWordsAndNothingElse(GameTestHelper helper) {
		Site site = new Site(helper, "finds-stamp");
		BlockPos first = site.at(-1, 1, 2), second = site.at(1, 1, 2);
		site.level.setBlock(first, Blocks.OAK_SIGN.defaultBlockState(), 3);
		site.level.setBlock(second, Blocks.OAK_SIGN.defaultBlockState(), 3);
		SignBlockEntity from = (SignBlockEntity) site.level.getBlockEntity(first), to = (SignBlockEntity) site.level.getBlockEntity(second);
		Component trick = Component.literal("Free coins").withStyle(style -> style.withClickEvent(new ClickEvent.RunCommand("op me")));
		List<Component> words = List.of(trick, Component.literal("this way"), Component.empty(), Component.literal("-->"));
		from.setText(new SignText(words, words, DyeColor.RED, true), from.getSlotPlayerIsFacing(site.player));
		site.hold(Finds.STAMP);
		site.check(!site.use(Finds::stamp, AbilityContext.block(second)), "It took the words off an empty sign");
		site.check(site.use(Finds::stamp, AbilityContext.block(first)), "It did not take the words");
		site.check(site.use(Finds::stamp, AbilityContext.block(second)), "It did not print");
		SignText printed = to.getText(to.getSlotPlayerIsFacing(site.player));
		site.check(printed.getMessages(false).stream().map(Component::getString).toList().equals(List.of("Free coins", "this way", "", "-->")), "It says " + printed.getMessages(false));
		site.check(printed.getColor() == DyeColor.RED && printed.hasGlowingText() && !printed.hasAnyClickCommands(false), "It printed the wrong things with it");
		site.check(site.use(Finds::washStamp, AbilityContext.NONE) && ProofStamp.lines(site.player.getMainHandItem()).isEmpty(), "It is not clean");
		site.done();
	}

	@GameTest(maxTicks = 600)
	public void theSmallToolsDoWhatTheySay(GameTestHelper helper) {
		Site site = new Site(helper, "finds-tools");
		// The keys open an iron door by hand.
		BlockPos door = site.at(2, 1, 2);
		site.level.setBlock(door, Blocks.IRON_DOOR.defaultBlockState(), 3);
		site.level.setBlock(door.above(), Blocks.IRON_DOOR.defaultBlockState().setValue(DoorBlock.HALF, DoubleBlockHalf.UPPER), 3);
		site.hold(Finds.KEYS);
		site.check(site.use(Finds::letIn, AbilityContext.block(door)) && site.level.getBlockState(door).getValue(DoorBlock.OPEN), "The door stayed shut");
		site.check(site.use(Finds::letIn, AbilityContext.block(door)) && !site.level.getBlockState(door).getValue(DoorBlock.OPEN), "The door stayed open");

		// A light goes down and comes back.
		site.hold(Finds.LIGHT);
		site.look(site.at(0, 0, 3), Direction.UP);
		BlockPos lamp = site.at(0, 1, 3);
		site.check(site.use(Finds::leaveLight, AbilityContext.NONE) && site.level.getBlockState(lamp).is(Blocks.LIGHT) && site.level.getBlockState(lamp).getValue(LightBlock.LEVEL) == 15, "There is no light");
		site.check(site.use(Finds::takeLight, AbilityContext.NONE) && site.level.getBlockState(lamp).isAir(), "The light did not come back");

		// The hand reaches while it is in the other hand and no longer.
		double reach = site.player.blockInteractionRange(), arm = site.player.entityInteractionRange();
		site.player.setItemSlot(EquipmentSlot.OFFHAND, CustomItems.stack(Finds.HAND, 1));
		SpareHand.look(site.player);
		site.check(site.player.blockInteractionRange() == reach + SpareHand.REACH && site.player.entityInteractionRange() == arm, "It reaches " + site.player.blockInteractionRange());
		site.player.setItemSlot(EquipmentSlot.OFFHAND, ItemStack.EMPTY);
		SpareHand.look(site.player);
		site.check(site.player.blockInteractionRange() == reach && site.player.getAttribute(Attributes.BLOCK_INTERACTION_RANGE) != null, "It still reaches");

		// The scales count and take nothing.
		site.level.setBlock(site.at(-2, 1, 2), Blocks.BARREL.defaultBlockState(), 3);
		BarrelBlockEntity barrel = (BarrelBlockEntity) site.level.getBlockEntity(site.at(-2, 1, 2));
		barrel.setItem(3, new ItemStack(Items.DIAMOND, 12));
		Selling.Worth worth = Selling.worth(site.player, barrel, barrel.getContainerSize());
		site.check(worth.coins() > 0 && worth.items() == 12 && barrel.getItem(3).getCount() == 12, "The scales say " + worth);
		site.hold(Finds.SCALES);
		site.check(site.use(Finds::weigh, AbilityContext.block(site.at(-2, 1, 2))), "They did not weigh the barrel");
		site.done();
	}

	@GameTest(maxTicks = 600)
	public void nothingGetsPastTheDoorstop(GameTestHelper helper) {
		Site site = new Site(helper, "finds-door");
		site.awake(() -> doorstop(site));
	}

	private static void doorstop(Site site) {
		GameTestHelper helper = site.helper;
		Mob zombie = site.mob(EntityTypes.HUSK, 0, 9);
		zombie.setTarget(site.player);
		site.hold(Finds.STOP);
		site.check(site.use(Finds::hold, AbilityContext.NONE), "It was not kicked in");
		double[] nearest = {99};
		String[] ended = {null};
		site.each(() -> {
			if (Act.of(site.player, Doorstop.class) != null) {
				zombie.setTarget(site.player);
				nearest[0] = Math.min(nearest[0], zombie.getZ() - site.player.getZ());
			} else if (ended[0] == null) {
				ended[0] = "over at " + helper.getTick() + ", " + site.player() + ", husk at " + zombie.position() + " alive " + zombie.isAlive();
			}
		});
		site.later(Doorstop.HOLDS + 4, () -> {
			site.check(nearest[0] < 4, "It never came near the line: " + nearest[0] + ", " + ended[0]);
			site.check(nearest[0] > 1.4, "It got through to " + nearest[0]);
			site.done();
		});
	}

	@GameTest(maxTicks = 600)
	public void theWaterCarriesUpAndLandsSoftly(GameTestHelper helper) {
		Site site = new Site(helper, "finds-water");
		site.awake(() -> water(site));
	}

	private static void water(Site site) {
		GameTestHelper helper = site.helper;
		Mob pig = site.mob(EntityTypes.PIG, 0, 4);
		pig.setNoAi(false);
		site.hold(Finds.CUP);
		site.look(site.at(0, 0, 4), Direction.UP);
		site.check(site.use(Finds::pour, AbilityContext.NONE), "It was not poured");
		double[] highest = {0};
		float health = pig.getHealth();
		String[] ended = {null};
		site.each(() -> {
			highest[0] = Math.max(highest[0], pig.getY() - HIGH - 1);
			if (ended[0] == null && Act.of(site.player, StandingWater.class) == null) {
				ended[0] = "over at " + helper.getTick() + ", " + site.player();
			}
		});
		site.later(90, () -> {
			site.check(highest[0] > StandingWater.HIGH - 3 && highest[0] < StandingWater.HIGH + 4, "It rose to " + highest[0]);
			site.check(ended[0] == null, "The water stood too short a time: " + ended[0]);
			Act.of(site.player, StandingWater.class).finish(false);
		});
		site.later(170, () -> {
			site.check(pig.isAlive() && pig.getHealth() == health, "It was hurt: " + pig.getHealth() + " of " + health);
			site.done();
		});
	}

	@GameTest(maxTicks = 600)
	public void threeStepsAndNoMore(GameTestHelper helper) {
		Site site = new Site(helper, "finds-steps");
		site.hold(Finds.STEP);
		site.check(!site.use(Finds::stepUp, AbilityContext.NONE), "It worked on the ground");
		site.player.teleportTo(site.level, site.player.getX(), HIGH + 12, site.player.getZ(), Set.of(), 0, 0, true);
		site.player.setOnGround(false);
		for (int i = 1; i <= AirSteps.STEPS; i++) {
			site.check(site.use(Finds::stepUp, AbilityContext.NONE) && site.player.getDeltaMovement().y > 0.5, "Step " + i + " did not come");
		}
		site.check(!site.use(Finds::stepUp, AbilityContext.NONE), "There was a fourth step");
		site.later(6, () -> {
			site.player.setOnGround(true);
			site.later(6, () -> {
				site.check(AirSteps.taken(site.player) == 0, "They do not count again after landing");
				site.done();
			});
		});
	}

	@GameTest(maxTicks = 600)
	public void theCardShowsWhereAnArrowLands(GameTestHelper helper) {
		Site site = new Site(helper, "finds-card");
		site.awake(() -> card(site));
	}

	private static void card(Site site) {
		site.player.setYRot(0);
		site.player.setXRot(35);
		RangeCard.Path ground = RangeCard.path(site.player, site.player.getLookAngle().scale(3));
		site.check(ground.meets() == null && ground.lands() != null && Math.abs(ground.lands().y - HIGH - 1) < 0.01, "It lands at " + ground.lands());
		Mob pig = site.mob(EntityTypes.PIG, 0, 6);
		site.player.lookAt(EntityAnchorArgument.Anchor.EYES, pig.position().add(0, 0.6, 0));
		RangeCard.Path beast = RangeCard.path(site.player, site.player.getLookAngle().scale(3));
		site.check(beast.meets() == pig, "It meets " + beast.meets());
		site.done();
	}
}
