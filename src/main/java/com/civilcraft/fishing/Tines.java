package com.civilcraft.fishing;

import com.civilcraft.core.player.Profiles;
import com.civilcraft.core.text.Txt;
import com.civilcraft.fishing.Water.Habitat;
import com.civilcraft.fishing.Water.Hour;
import com.civilcraft.fishing.Water.Sky;
import com.civilcraft.fishing.Water.Spot;
import com.civilcraft.items.CustomItems;
import com.civilcraft.vfx.Sfx;
import java.util.List;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.item.ItemStack;
import org.jspecify.annotations.Nullable;

/** The three tines of Poseidon's Trident. Each lies in one water and comes up beside the catch, by luck or in the end by patience. */
public final class Tines {
	public static final String SALT = "salt_tine";
	public static final String STORM = "storm_tine";
	public static final String FAR = "far_tine";

	/** The Fishing level before a line is strong enough to lift one. */
	static final int LEVEL = 25;
	static final double CHANCE = 0.015;
	/** A tine that has not come up in this many catches from its own water comes up on the next. */
	static final int PATIENCE = 120;

	private Tines() {
	}

	/** The tine that lies in this water, or null. A copy's water only ever holds the far one. */
	public static @Nullable String in(Spot spot) {
		if (spot.level() < LEVEL) {
			return null;
		}
		if (spot.copy() > 0) {
			return FAR;
		}
		if (spot.sky() == Sky.STORM && spot.habitat() != Habitat.CAVE) {
			return STORM;
		}
		return spot.habitat() == Habitat.DEEP_SEA && spot.hour() == Hour.NIGHT ? SALT : null;
	}

	/** Whether it comes up, after {@code missed} catches from its water without it. */
	static boolean rises(int missed, double roll) {
		return missed >= PATIENCE || roll < CHANCE;
	}

	/** Called for every catch from water, once the fish are settled. */
	static void bite(ServerPlayer player, Spot spot, List<ItemStack> loot) {
		String tine = in(spot);
		if (tine == null) {
			return;
		}
		AnglerBook book = Catches.book(player);
		int missed = book.tineCasts.getOrDefault(tine, 0);
		Profiles.of(player).markDirty();
		if (!rises(missed, player.getRandom().nextDouble())) {
			book.tineCasts.put(tine, missed + 1);
			return;
		}
		book.tineCasts.remove(tine);
		loot.add(CustomItems.stack(tine, 1));
		Txt.send(player, "&bSomething heavy comes up with the catch. &7It is a &6" + CustomItems.get(tine).name() + "&7.");
		Sfx.play(player.level(), player.position(), SoundEvents.TRIDENT_RETURN, 1f, 0.6f);
	}
}
