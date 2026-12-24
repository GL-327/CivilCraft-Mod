package com.civilcraft.world.labs;

import com.civilcraft.core.text.Txt;
import com.civilcraft.items.CustomItems;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Scene;
import com.civilcraft.vfx.Xf;
import com.civilcraft.world.protect.Protection;
import com.civilcraft.world.station.Station;
import com.civilcraft.world.station.StationType;
import com.civilcraft.world.station.StationTypes;
import com.civilcraft.world.station.Stations;
import java.util.UUID;
import net.fabricmc.fabric.api.event.player.UseBlockCallback;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * The computer desk beside a ring. It is a station: a block with a drawn desk and screen on it. Using it opens the desk's list.
 * It can be unbolted from its menu and carried off, and put down again on the empty spot by a ring or anywhere a new ring can
 * stand in front of it.
 */
final class Desk {
	private static StationType type;

	private Desk() {
	}

	static void init() {
		type = StationTypes.register(StationType.of(Parts.DESK, "&bComputer Desk")
			.block(Blocks.BARRIER)
			.prompt("Use the desk")
			.dress(Desk::dress)
			.onUse(Desk::use)
			.onPickUp((player, station) -> give(player)));
		UseBlockCallback.EVENT.register((player, level, hand, hit) -> {
			if (!(player instanceof ServerPlayer sp) || !(level instanceof ServerLevel sl) || hand != InteractionHand.MAIN_HAND
				|| !Parts.DESK.equals(CustomItems.idOf(sp.getMainHandItem()))) {
				return InteractionResult.PASS;
			}
			BlockPos clicked = hit.getBlockPos();
			put(sp, sl, sl.getBlockState(clicked).canBeReplaced() ? clicked : clicked.relative(hit.getDirection()));
			return InteractionResult.SUCCESS;
		});
	}

	static boolean present(ServerLevel level, Door door) {
		Station station = Stations.at(level, door.desk());
		return station != null && Parts.DESK.equals(station.type);
	}

	/** Bolts a desk down beside a doorway. */
	static @Nullable Station bolt(ServerLevel level, Door door, @Nullable UUID owner) {
		if (present(level, door)) {
			return Stations.at(level, door.desk());
		}
		return Stations.place(type, level, door.desk(), door.deskFacing(), owner);
	}

	/** Puts a carried desk down: back by a ring that has lost its desk, or as the start of a new doorway at a base. */
	private static void put(ServerPlayer player, ServerLevel level, BlockPos at) {
		if (!Protection.allow(player, Protection.Action.PLACE, at)) {
			return;
		}
		Door door = Doors.withoutDesk(level, at);
		if (door == null) {
			door = Doors.planned(level, at, player.getDirection());
			String why = Doors.refusal(player, level, door);
			if (why != null) {
				Txt.actionBar(player, "&c" + why);
				return;
			}
			Doors.add(door);
			Txt.send(player, "&bThe desk is bolted down. Its ring goes in front of it. The outline shows where each part goes. A part used on the desk goes in by itself.");
		} else {
			Txt.send(player, "&bThe desk is bolted back in its place.");
		}
		if (bolt(level, door, player.getUUID()) == null) {
			Txt.actionBar(player, "&cThe desk will not go there.");
			return;
		}
		if (!player.isCreative()) {
			player.getMainHandItem().shrink(1);
		}
		Doors.changed(door);
		com.civilcraft.vfx.Sfx.play(level, Vec3.atCenterOf(at), SoundEvents.ANVIL.placeSound().orElseThrow().value(), 0.6f, 1.2f);
	}

	/** Unbolts a desk for whoever asked at its menu. A desk whose doorway may only dial a fixed list stays where it is. */
	static void unbolt(ServerPlayer player, Station station, Door door) {
		if (door.only != null) {
			Txt.actionBar(player, "&cThis desk is bolted down for good.");
			return;
		}
		door.dialled = null;
		Stations.pickUp(player, station);
		Doors.changed(door);
		Txt.send(player, "&7The desk comes away. The ring stays where it is, dark until a desk is bolted back.");
	}

	private static void give(ServerPlayer player) {
		ItemStack desk = CustomItems.stack(Parts.DESK, 1);
		if (!player.getInventory().add(desk)) {
			player.drop(desk, false, net.minecraft.util.Prediction.PREDICTED);
		}
	}

	private static void use(ServerPlayer player, Station station) {
		if (!com.civilcraft.core.config.Config.get().labs) {
			Txt.actionBar(player, "&7The screen is dark. Nothing answers.");
			return;
		}
		Door door = Doors.byDesk(player.level(), station.pos);
		if (door == null) {
			Txt.actionBar(player, "&7The screen says there is no ring on this line.");
			return;
		}
		if (!Doors.fitFromDesk(player, door)) {
			new DeskMenu(player, station, door).open();
		}
	}

	/** A desk top on two legs, a screen facing whoever sits at it and its glow. The block it stands on is its own. */
	private static void dress(Scene host, Station station) {
		Direction facing = station.facing;
		float yaw = -facing.toYRot();
		host.add(Displays.block(Blocks.POLISHED_DEEPSLATE_SLAB.defaultBlockState(), Xf.at(0, -0.25, 0).rotY(yaw).scale(2.4f, 0.5f, 1.0f).centered()));
		for (int side : new int[] {-1, 1}) {
			host.add(Displays.block(Blocks.POLISHED_BLACKSTONE.defaultBlockState(), Xf.at(turn(side * 1.0, -0.62, 0, yaw)).rotY(yaw).scale(0.2f, 0.75f, 0.8f).centered()));
		}
		host.add(Displays.block(Blocks.CONCRETE.black().defaultBlockState(), Xf.at(turn(0, 0.35, 0.15, yaw)).rotY(yaw).scale(1.3f, 0.8f, 0.1f).centered()));
		host.add(Displays.fullBright(Displays.block(Blocks.SEA_LANTERN.defaultBlockState(), Xf.at(turn(0, 0.35, 0.09, yaw)).rotY(yaw).scale(1.1f, 0.62f, 0.02f).centered())));
		host.add(Displays.block(Blocks.IRON_BARS.defaultBlockState(), Xf.at(turn(0, -0.05, 0.2, yaw)).rotY(yaw).scale(0.15f, 0.25f, 0.15f).centered()));
	}

	/** A point of the desk's own layout turned the way the desk faces. Display translations are not turned with the model. */
	private static Vec3 turn(double x, double y, double z, float yaw) {
		return new Vec3(x, y, z).yRot((float) Math.toRadians(yaw));
	}
}
