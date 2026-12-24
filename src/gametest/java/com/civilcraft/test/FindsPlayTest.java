package com.civilcraft.test;

import com.civilcraft.items.CustomItems;
import com.civilcraft.items.ability.finds.Finds;
import com.mojang.blaze3d.platform.InputConstants;
import java.util.Locale;
import net.minecraft.core.BlockPos;
import net.minecraft.world.Container;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.SlabBlock;
import net.minecraft.world.phys.AABB;

/** The sixteen finds of the server world, each held and used as a player would use it. {@code -Ptests=finds} runs it. */
public class FindsPlayTest extends ThingsPlay {
	public FindsPlayTest() {
		super("finds", Finds.ALL);
	}

	@Override
	protected void play() {
		span();
		steps();
		water();
		keys();
		bell();
		jar();
		notice();
		scales();
		strap();
		twine();
		stamp();
		light();
		hand();
		card();
		lamp();
		doorstop();
	}

	private void span() {
		take(Finds.SPAN);
		fill(-8, -4, -4, 8, -1, -15, "air");
		stand(0, -3, 18);
		use();
		context.waitTicks(30);
		shot("spare_span-laid");
		outside("spare_span-outside");
		expect(server.computeOnServer(s -> s.overworld().getBlockState(at(0, -1, -9)).getBlock() instanceof SlabBlock), "there is no bridge");
		context.getInput().holdKeyFor(options -> options.keyUp, 60);
		context.waitTicks(4);
		shot("spare_span-over");
		expect(place().z < -10 && place().y > GROUND - 0.6, "nobody got across: " + place());
	}

	private void steps() {
		take(Finds.STEP);
		context.getInput().holdKey(options -> options.keyUp);
		context.getInput().holdKeyFor(options -> options.keyJump, 3);
		context.waitTicks(3);
		double highest = 0;
		for (int i = 0; i < 3; i++) {
			use();
			context.waitTicks(4);
			if (i == 1) {
				outside("last_step-outside");
			}
			context.waitTicks(4);
			highest = Math.max(highest, place().y - GROUND);
		}
		shot("last_step-up");
		context.getInput().releaseKey(options -> options.keyUp);
		expect(highest > 4.5, "three steps only came to " + highest);
		context.waitTicks(50);
	}

	private void water() {
		take(Finds.CUP);
		stand(0, 0, 25);
		use();
		context.waitTicks(24);
		shot("well_cup-stands");
		outside("well_cup-outside");
		BlockPos foot = server.computeOnServer(s -> player(s).blockPosition());
		context.getInput().holdKeyFor(options -> options.keyUp, 14);
		double highest = 0;
		for (int i = 0; i < 12; i++) {
			context.waitTicks(5);
			highest = Math.max(highest, place().y - GROUND);
		}
		outside("well_cup-up");
		shot("well_cup-top");
		expect(highest > 12, "the water carried up " + highest + " from " + foot);
		context.waitTicks(20);
	}

	private void keys() {
		take(Finds.KEYS);
		fill(-3, 0, -3, 3, 4, -3, "smooth_stone");
		put(0, 0, -3, "iron_door[facing=south,half=lower]");
		put(0, 1, -3, "iron_door[facing=south,half=upper]");
		stand(0, 0, 10);
		use();
		context.waitTicks(8);
		shot("porters_keys-open");
		expect(server.computeOnServer(s -> s.overworld().getBlockState(at(0, 0, -3)).getValue(DoorBlock.OPEN)), "the iron door stayed shut");
	}

	private void bell() {
		take(Finds.TWIN);
		give(1, new ItemStack(Items.WHEAT, 8));
		cow(-1.2, -2.4);
		cow(1.2, -2.4);
		context.getInput().pressKey(options -> options.keyHotbarSlots[1]);
		context.waitTicks(6);
		for (int yaw : new int[] {153, 207}) {
			server.runCommand(String.format(Locale.ROOT, "tp @a %.1f %d 0.5 %d 18", x + 0.5, GROUND, yaw));
			context.waitTicks(8);
			use();
			context.waitTicks(4);
		}
		context.waitTicks(100);
		shot("twin_bell-calves");
		expect(cows() == 4, "two cows and a bell came to " + cows());
	}

	private void jar() {
		take(Finds.JAR);
		cow(0, -2);
		context.waitTicks(10);
		stand(0, 0, 20);
		use();
		context.waitTicks(8);
		shot("air_hole_jar-in");
		expect(cows() == 0, "the cow did not go in the jar");
		context.waitTicks(10);
		stand(0, 0, 40);
		use();
		context.waitTicks(8);
		shot("air_hole_jar-out");
		expect(cows() == 1, "the cow did not come out of the jar");
	}

	private void notice() {
		take(Finds.NOTICE);
		stand(0, 0, 38);
		use();
		context.waitTicks(12);
		shot("closure_notice-up");
		stand(0, 2, 10);
		shot("closure_notice-read");
	}

	private void scales() {
		take(Finds.SCALES);
		put(0, 0, -2, "barrel[facing=up]");
		fillBox(0, 0, -2);
		stand(0, 0, 30);
		use();
		context.waitTicks(6);
		shot("honest_scales-says");
	}

	private void strap() {
		take(Finds.STRAP);
		put(0, 0, -2, "chest[facing=south]");
		fillBox(0, 0, -2);
		stand(0, 0, 32);
		use();
		context.waitTicks(8);
		shot("this_way_up-lifted");
		expect(server.computeOnServer(s -> s.overworld().getBlockState(at(0, 0, -2)).isAir()), "the chest was not lifted");
		stand(8, 0, 40);
		use();
		context.waitTicks(8);
		shot("this_way_up-down");
		expect(server.computeOnServer(s -> {
			for (BlockPos pos : BlockPos.betweenClosed(at(5, -1, -5), at(11, 2, 2))) {
				if (s.overworld().getBlockEntity(pos) instanceof Container box && box.getItem(4).is(Items.DIAMOND) && box.getItem(4).getCount() == 9) {
					return true;
				}
			}
			return false;
		}), "the chest and what was in it did not come down again");
	}

	private void twine() {
		take(Finds.TWINE);
		fill(-4, 0, -12, 4, 4, -8, "light_gray_concrete");
		stand(0, 0, 0);
		server.runCommand(String.format(Locale.ROOT, "tp @a %.1f %d 0.5 206 8", x + 0.5, GROUND));
		context.waitTicks(10);
		use();
		context.waitTicks(10);
		server.runCommand(String.format(Locale.ROOT, "tp @a %.1f %d 0.5 154 -18", x + 0.5, GROUND));
		context.waitTicks(10);
		use();
		context.waitTicks(12);
		stand(0, 4, 4);
		shot("surveyors_twine-box");
	}

	private void stamp() {
		take(Finds.STAMP);
		put(-1, 0, -2, "oak_sign[rotation=0]{front_text:{messages:[\"Fresh\",\"bread\",\"every\",\"morning\"],color:\"red\"}}");
		put(1, 0, -2, "birch_sign[rotation=0]");
		server.runCommand(String.format(Locale.ROOT, "tp @a %.1f %d 0.5 157 24", x + 0.5, GROUND));
		context.waitTicks(10);
		use();
		context.waitTicks(10);
		server.runCommand(String.format(Locale.ROOT, "tp @a %.1f %d 0.5 203 24", x + 0.5, GROUND));
		context.waitTicks(10);
		use();
		context.waitTicks(10);
		stand(0, 1, 18);
		shot("proof_stamp-both");
	}

	private void light() {
		server.runCommand("time set 18000");
		take(Finds.LIGHT);
		fill(-5, 0, -8, 5, 5, -8, "bricks");
		for (int step = 0; step < 3; step++) {
			stand(0, -step, 30);
			use();
			context.waitTicks(8);
		}
		stand(0, 3, 12);
		shot("pocket_of_light-night");
		expect(server.computeOnServer(s -> {
			int lights = 0;
			for (BlockPos pos : BlockPos.betweenClosed(at(-3, 0, -8), at(3, 3, 3))) {
				lights += s.overworld().getBlockState(pos).is(Blocks.LIGHT) ? 1 : 0;
			}
			return lights;
		}) == 3, "three lights were left and others are there");
		server.runCommand("time set 3000");
	}

	private void hand() {
		take(Finds.HAND);
		server.runOnServer(s -> {
			player(s).setItemSlot(EquipmentSlot.OFFHAND, CustomItems.stack(Finds.HAND, 1));
			player(s).getInventory().setItem(0, new ItemStack(Items.OAK_PLANKS, 16));
		});
		put(0, 1, -6, "stone");
		context.waitTicks(12);
		stand(0, 0, 0);
		use();
		context.waitTicks(8);
		shot("spare_hand-reaches");
		expect(server.computeOnServer(s -> s.overworld().getBlockState(at(0, 1, -5)).is(Blocks.OAK_PLANKS)), "it did not reach six blocks");
	}

	private void card() {
		take(Finds.CARD);
		server.runOnServer(s -> {
			player(s).setItemSlot(EquipmentSlot.OFFHAND, CustomItems.stack(Finds.CARD, 1));
			player(s).getInventory().setItem(0, new ItemStack(Items.BOW));
			player(s).getInventory().setItem(3, new ItemStack(Items.ARROW, 16));
		});
		cow(3, -16);
		stand(0, 0, -6);
		context.getInput().holdMouse(InputConstants.MOUSE_BUTTON_RIGHT);
		context.waitTicks(30);
		shot("range_card-ground");
		server.runCommand(String.format(Locale.ROOT, "execute as @a at @s run rotate @s facing entity @e[type=minecraft:cow,limit=1,sort=nearest] eyes"));
		context.waitTicks(6);
		shot("range_card-cow");
		context.getInput().releaseMouse(InputConstants.MOUSE_BUTTON_RIGHT);
		context.waitTicks(20);
	}

	private void lamp() {
		take(Finds.WICK);
		fill(-9, 0, -9, 9, 6, -9, "stone_bricks");
		for (int i = -2; i <= 2; i++) {
			foe(i * 3, -13 - Math.abs(i) * 3, 0.02);
		}
		context.waitTicks(10);
		use();
		context.waitTicks(46);
		shot("keepers_wick-marks");
		outside("keepers_wick-outside");
		context.waitTicks(20);
	}

	private void doorstop() {
		take(Finds.STOP);
		for (int i = -2; i <= 2; i++) {
			foe(i * 1.6, -9 - (i & 1) * 2, 0.24);
		}
		use();
		context.waitTicks(20);
		outside("doorstop-outside");
		double[] nearest = {99};
		for (int i = 0; i < 9; i++) {
			context.waitTicks(10);
			nearest[0] = Math.min(nearest[0], server.computeOnServer(s -> s.overworld().getEntitiesOfClass(net.minecraft.world.entity.monster.zombie.Husk.class, new AABB(at(0, 0, 0)).inflate(24)).stream()
				.mapToDouble(husk -> player(s).getZ() - husk.getZ()).min().orElse(99)));
			if (i == 3) {
				shot("doorstop-holds");
			}
		}
		expect(nearest[0] > 1.4 && nearest[0] < 5, "the nearest came to " + nearest[0]);
		server.runCommand("kill @e[type=minecraft:husk]");
	}
}
