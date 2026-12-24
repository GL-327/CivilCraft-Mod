package com.civilcraft.items.ability.survey;

import com.civilcraft.core.Tasks;
import com.civilcraft.core.gui.TextInput;
import com.civilcraft.core.text.Txt;
import com.civilcraft.items.AbilityUse;
import com.civilcraft.items.CustomItems;
import com.civilcraft.items.ItemData;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Terrain;
import com.civilcraft.world.capitol.Capitol;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * The File Tracer: a tag cut to follow one file. Sneak and use it to name whose file. Use it and it flies a short way in
 * the direction the file gives, with an error that grows with the distance, then drops where it lands or breaks. It will
 * not work on someone offline, in another world or in the Capitol, and says so without being used up.
 */
public final class Tracer {
	public static final String ID = "file_tracer";

	/** How far one flight goes, in blocks, and how many ticks it takes. */
	static final double FLIGHT = 24;
	private static final int FLIGHT_TICKS = 20;
	/** The chance it breaks on landing, the same as the thing it is modelled on. */
	static final double BREAK_CHANCE = 0.2;
	/** The aim is off by at most this many degrees, from a floor out to a ceiling as the other player gets further away. */
	static final double MIN_ERROR = 5;
	static final double MAX_ERROR = 60;
	static final double ERROR_PER_BLOCK = 0.05;
	private static final String TARGET = "target";
	private static final int NAME_LENGTH = 16;

	private Tracer() {
	}

	/** The most the aim can be off, in degrees, at this distance. */
	static double errorDegrees(double distance) {
		return Math.clamp(MIN_ERROR + distance * ERROR_PER_BLOCK, MIN_ERROR, MAX_ERROR);
	}

	/** The unit heading, as x and z, for a target {@code dx}, {@code dz} away. {@code roll} is from -1 to 1 and picks how much of the error is used. */
	static double[] heading(double dx, double dz, double distance, double roll) {
		double yaw = Math.atan2(dz, dx) + Math.toRadians(errorDegrees(distance) * Math.clamp(roll, -1, 1));
		return new double[] {Math.cos(yaw), Math.sin(yaw)};
	}

	/** How far it flies: a short way, and never past the target. */
	static double flight(double distance) {
		return Math.min(FLIGHT, Math.max(0, distance));
	}

	/** Whether the tracer breaks on landing, for a roll from 0 up to 1. */
	static boolean breaks(double roll) {
		return roll < BREAK_CHANCE;
	}

	/** Why the file cannot be traced, or null when it can. */
	static @Nullable String refusal(boolean online, boolean sameWorld, boolean inCapitol, boolean self) {
		if (self) {
			return "That is your own file.";
		}
		if (!online) {
			return "That file shows nobody on site by that name.";
		}
		if (!sameWorld) {
			return "That file puts them in another world.";
		}
		return inCapitol ? "That file is kept inside the Capitol. It will not say where." : null;
	}

	/** A name worth keeping: trimmed, and blank when nothing usable was typed. */
	static String cleanName(String typed) {
		String name = typed == null ? "" : typed.trim();
		if (name.length() > NAME_LENGTH || !name.matches("[A-Za-z0-9_]*")) {
			return "";
		}
		return name;
	}

	public static @Nullable String target(ItemStack stack) {
		return ItemData.of(stack).extra().getString(TARGET).filter(name -> !name.isBlank()).orElse(null);
	}

	/** Right click: names the target when there is none, otherwise sends the tracer off. False means nothing was used. */
	public static boolean use(AbilityUse use) {
		ServerPlayer player = use.player();
		String name = target(use.stack());
		if (name == null) {
			ask(player, "");
			return false;
		}
		ServerPlayer target = Tasks.server().getPlayerList().getPlayerByName(name);
		boolean sameWorld = target != null && target.level() == player.level();
		String refusal = refusal(target != null, sameWorld, target != null && Capitol.contains(target.level(), target.blockPosition()), target == player);
		if (refusal != null) {
			Txt.send(player, "&c" + refusal);
			return false;
		}
		ItemStack flying = use.stack().copyWithCount(1);
		if (!player.isCreative()) {
			use.stack().shrink(1);
		}
		launch(player, flying, target);
		return true;
	}

	/** Sneak and right click: asks whose file to follow. */
	public static boolean rename(AbilityUse use) {
		String current = target(use.stack());
		ask(use.player(), current == null ? "" : current);
		return false;
	}

	private static void ask(ServerPlayer player, String initial) {
		TextInput.ask(player, "&8Whose file?", initial, text -> {
			String name = cleanName(text);
			ItemStack held = player.getMainHandItem();
			if (!ID.equals(CustomItems.idOf(held))) {
				Txt.send(player, "&cKeep the File Tracer in your hand.");
				return;
			}
			if (name.isEmpty()) {
				Txt.send(player, "&cThe desk wants a player name: letters, digits and underscores, up to " + NAME_LENGTH + ".");
				return;
			}
			if (name.equalsIgnoreCase(player.getPlainTextName())) {
				Txt.send(player, "&c" + refusal(true, true, false, true));
				return;
			}
			ServerPlayer online = Tasks.server().getPlayerList().getPlayerByName(name);
			String exact = online != null ? online.getPlainTextName() : name;
			ItemData.editExtra(held, tag -> tag.putString(TARGET, exact));
			Txt.send(player, "&bThe tracer is cut to &f" + exact + "&b's file.");
		});
	}

	private static void launch(ServerPlayer player, ItemStack flying, ServerPlayer target) {
		ServerLevel level = player.level();
		Vec3 from = player.position();
		double dx = target.getX() - from.x;
		double dz = target.getZ() - from.z;
		double distance = Math.sqrt(dx * dx + dz * dz);
		double[] heading = heading(dx, dz, distance, player.getRandom().nextDouble() * 2 - 1);
		double reach = flight(distance);
		double x = from.x + heading[0] * reach;
		double z = from.z + heading[1] * reach;
		double ground = Terrain.surface(level, x, z, from.y + 2, 12, 24, new BlockPos.MutableBlockPos());
		Vec3 end = new Vec3(x, Double.isNaN(ground) ? from.y : ground, z);
		Vec3 start = player.getEyePosition();
		boolean breaks = breaks(player.getRandom().nextDouble());
		Sfx.play(level, start, SoundEvents.ENDER_EYE_LAUNCH, 1f, 1f);
		int[] step = {0};
		Tasks.Handle[] handle = new Tasks.Handle[1];
		handle[0] = Tasks.every(1, () -> {
			step[0]++;
			double t = step[0] / (double) FLIGHT_TICKS;
			double arc = Math.sin(Math.PI * Math.min(1, t)) * 2;
			Vec3 at = start.lerp(end.add(0, 0.5, 0), Math.min(1, t)).add(0, arc, 0);
			level.sendParticles(ParticleTypes.END_ROD, at.x, at.y, at.z, 2, 0.05, 0.05, 0.05, 0.01);
			level.sendParticles(ParticleTypes.PORTAL, at.x, at.y, at.z, 3, 0.1, 0.1, 0.1, 0.2);
			if (step[0] >= FLIGHT_TICKS) {
				handle[0].cancel();
				land(level, end, flying, breaks);
			}
		});
	}

	private static void land(ServerLevel level, Vec3 end, ItemStack flying, boolean breaks) {
		if (breaks) {
			Sfx.burst(level, end.add(0, 0.5, 0), ParticleTypes.POOF, 12, 0.1);
			Sfx.play(level, end, SoundEvents.ENDER_EYE_DEATH, 1f, 1f);
			return;
		}
		level.addFreshEntity(new ItemEntity(level, end.x, end.y + 0.3, end.z, flying));
		Sfx.play(level, end, SoundEvents.AMETHYST_BLOCK_CHIME, 1f, 1.4f);
	}
}
