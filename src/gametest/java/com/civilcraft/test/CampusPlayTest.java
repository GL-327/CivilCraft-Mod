package com.civilcraft.test;

import com.civilcraft.items.ability.campus.Campus;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.StairBlock;

/** The ten finds of the lab cities, each held and used as a player would use it. {@code -Ptests=campus} runs it. */
public class CampusPlayTest extends ThingsPlay {
	public CampusPlayTest() {
		super("campus", Campus.ALL);
	}

	@Override
	protected void play() {
		screwdriver();
		paper();
		can();
		stethoscope();
		torch();
		weight();
		slippers();
		recorder();
		tray();
		cart();
	}

	private void screwdriver() {
		take(Campus.SCREWDRIVER);
		put(0, 0, -2, "oak_stairs[facing=north]");
		stand(0, 0, 32);
		use();
		context.waitTicks(6);
		shot("screwdriver-turned");
		expect(server.computeOnServer(s -> s.overworld().getBlockState(at(0, 0, -2)).getValue(StairBlock.FACING)) == net.minecraft.core.Direction.EAST, "the stairs did not turn");
	}

	private void paper() {
		take(Campus.CARBON);
		// A little gate of stone bricks with a lantern, copied from its left foot to its right shoulder.
		for (int side : new int[] {-1, 1}) {
			fill(side, 0, -4, side, 2, -4, "stone_bricks");
			put(side, 3, -4, "stone_brick_slab[type=bottom]");
		}
		fill(-1, 3, -4, 1, 3, -4, "stone_bricks");
		put(0, 2, -4, "lantern[hanging=true]");
		face(-1, 0, -4);
		use();
		context.waitTicks(4);
		face(1, 3, -4);
		use();
		context.waitTicks(6);
		shot("carbon_paper-copied");
		give(1, new ItemStack(Items.STONE_BRICKS, 32));
		give(2, new ItemStack(Items.LANTERN, 4));
		// Beside it, one gate further on.
		server.runCommand("tp @a " + (x + 6.5) + " " + GROUND + " 0.5 180 0");
		context.waitTicks(10);
		faceTop(5, -1, -4);
		use();
		context.waitTicks(16);
		shot("carbon_paper-faint");
		face(5, 0, -4);
		use();
		context.waitTicks(12);
		shot("carbon_paper-filling");
		for (int i = 0; i < 4; i++) {
			face(i % 2 == 0 ? 7 : 6, i < 2 ? 1 : i, -4);
			use();
			context.waitTicks(14);
		}
		shot("carbon_paper-built");
		expect(server.computeOnServer(s -> s.overworld().getBlockState(at(5, 2, -4)).is(Blocks.STONE_BRICKS) && s.overworld().getBlockState(at(6, 3, -4)).is(Blocks.STONE_BRICKS)
			&& s.overworld().getBlockState(at(6, 2, -4)).is(Blocks.LANTERN)), "the second gate is not whole");
	}

	private void can() {
		take(Campus.CAN);
		fill(-2, -1, -6, 2, -1, -2, "farmland");
		fill(-2, 0, -6, 2, 0, -2, "wheat[age=2]");
		put(3, 0, -1, "water_cauldron[level=3]");
		face(3, 0, -1);
		use();
		context.waitTicks(8);
		faceTop(0, -1, -4);
		for (int i = 0; i < 3; i++) {
			use();
			context.waitTicks(i == 0 ? 6 : 64);
			if (i == 0) {
				shot("leaky_can-pours");
				context.waitTicks(58);
			}
		}
		shot("leaky_can-grown");
		expect(server.computeOnServer(s -> s.overworld().getBlockState(at(1, -1, -4)).getValue(net.minecraft.world.level.block.FarmlandBlock.MOISTURE)) > 4, "the field is dry");
	}

	private void stethoscope() {
		take(Campus.LISTENS);
		fill(-3, 0, -9, 3, 4, -2, "stone");
		fill(-1, 0, -7, 1, 2, -5, "air");
		put(1, 0, -7, "chest");
		server.runCommand("summon minecraft:zombie " + (x + 0.5) + " " + GROUND + " -5.5 {PersistenceRequired:1b}");
		context.waitTicks(20);
		stand(0, 0, 6);
		use();
		context.waitTicks(12);
		shot("stethoscope-listens");
		server.runCommand("kill @e[type=minecraft:zombie]");
	}

	private void torch() {
		take(Campus.TORCH);
		server.runCommand("time set 18000");
		fill(-4, 0, -14, 4, 4, 2, "stone");
		fill(-2, 0, -12, 2, 3, 1, "air");
		stand(0, 0, 4);
		context.waitTicks(30);
		shot("wind_up_torch-lights");
		context.getInput().holdKeyFor(options -> options.keyUp, 30);
		context.waitTicks(4);
		shot("wind_up_torch-walks");
		expect(context.computeOnClient(client -> client.level.getBrightness(net.minecraft.world.level.LightLayer.BLOCK, client.player.blockPosition())) > 10, "the torch does not light the way");
		server.runOnServer(s -> player(s).setItemSlot(EquipmentSlot.MAINHAND, ItemStack.EMPTY));
		context.waitTicks(16);
		expect(context.computeOnClient(client -> client.level.getBrightness(net.minecraft.world.level.LightLayer.BLOCK, client.player.blockPosition())) == 0, "the light stayed behind");
		server.runCommand("time set 3000");
	}

	private void weight() {
		take(Campus.WEIGHT);
		fill(-6, 0, -16, 6, 7, 3, "glass");
		fill(-5, 0, -15, 5, 7, 2, "water");
		server.runOnServer(s -> {
			player(s).setItemSlot(EquipmentSlot.OFFHAND, player(s).getMainHandItem().copy());
			player(s).setItemSlot(EquipmentSlot.MAINHAND, ItemStack.EMPTY);
		});
		server.runCommand("tp @a " + (x + 0.5) + " " + (GROUND + 6) + " 0.5 180 8");
		context.waitTicks(50);
		expect(place().y < GROUND + 0.3, "after two seconds and a half they are at " + (place().y - GROUND));
		double from = place().z;
		context.getInput().holdKeyFor(options -> options.keyUp, 40);
		double gone = from - place().z;
		outside("long_weight-walks");
		expect(gone > 6, "in two seconds they walked " + gone + " blocks under water");
	}

	private void slippers() {
		take(Campus.SLIPPERS);
		put(0, 0, -3, "sculk_sensor");
		context.waitTicks(30);
		context.getInput().holdKeyFor(options -> options.keyUp, 8);
		context.waitTicks(3);
		shot("night_slippers-unheard");
		expect(server.computeOnServer(s -> s.overworld().getBlockState(at(0, 0, -3)).getValue(net.minecraft.world.level.block.SculkSensorBlock.PHASE)) == net.minecraft.world.level.block.state.properties.SculkSensorPhase.INACTIVE,
			"the sculk heard them");
	}

	private void recorder() {
		take(Campus.RECORDER);
		// Out ahead, to the left and round a corner.
		for (int[] leg : new int[][] {{180, 34}, {90, 26}, {180, 20}}) {
			server.runCommand("execute as @a at @s run tp @s ~ ~ ~ " + leg[0] + " 12");
			context.waitTicks(3);
			context.getInput().holdKeyFor(options -> options.keyUp, leg[1] * 5);
		}
		server.runCommand("execute as @a at @s run tp @s ~ ~ ~ 0 30");
		context.waitTicks(6);
		use();
		context.waitTicks(24);
		shot("chart_recorder-back");
		outside("chart_recorder-outside");
		use();
	}

	private void tray() {
		take(Campus.TRAY);
		// A hill of snow, sixteen high, one block down for every two along.
		server.runOnServer(s -> {
			for (int z = 4; z >= -40; z--) {
				int high = Math.clamp((z + 36) / 2, 0, 16);
				for (int dx = -4; dx <= 4; dx++) {
					for (int y = 0; y < high; y++) {
						s.overworld().setBlock(at(dx, y, z), Blocks.SNOW_BLOCK.defaultBlockState(), 2);
					}
				}
			}
		});
		server.runCommand("tp @a " + (x + 0.5) + " " + (GROUND + 16) + " 1.5 180 12");
		context.waitTicks(20);
		double from = place().z;
		use();
		context.waitTicks(24);
		shot("canteen_tray-down");
		outside("canteen_tray-outside");
		context.waitTicks(40);
		shot("canteen_tray-below");
		double gone = from - place().z;
		context.getInput().holdKeyFor(options -> options.keyShift, 4);
		context.waitTicks(6);
		expect(gone > 35 && place().y < GROUND + 4, "the tray went " + gone + " blocks and stopped at " + place());
		expect(server.computeOnServer(s -> !player(s).isPassenger()), "nobody could get off the tray");
	}

	private void cart() {
		take(Campus.CART);
		fill(-3, -1, -60, 3, -1, 2, "gray_concrete");
		stand(0, 0, 8);
		double from = place().z;
		use();
		context.waitTicks(12);
		shot("cart_key-in");
		context.getInput().holdKey(options -> options.keyUp);
		context.waitTicks(40);
		shot("cart_key-drives");
		outside("cart_key-outside");
		context.waitTicks(20);
		double gone = from - place().z;
		context.getInput().releaseKey(options -> options.keyUp);
		context.getInput().holdKeyFor(options -> options.keyDown, 30);
		side("cart_key-side");
		context.getInput().holdKeyFor(options -> options.keyShift, 4);
		context.waitTicks(8);
		expect(gone > 20, "in three seconds the cart went " + gone + " blocks");
		expect(server.computeOnServer(s -> !player(s).isPassenger()), "nobody could get out of the cart");
	}
}
