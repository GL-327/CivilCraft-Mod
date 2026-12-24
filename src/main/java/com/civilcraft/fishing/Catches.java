package com.civilcraft.fishing;

import com.civilcraft.core.player.ProfileKey;
import com.civilcraft.core.player.Profiles;
import com.civilcraft.core.text.Txt;
import com.civilcraft.fishing.Water.Habitat;
import com.civilcraft.fishing.Water.Hour;
import com.civilcraft.fishing.Water.Sky;
import com.civilcraft.fishing.Water.Spot;
import com.civilcraft.skills.Skill;
import com.civilcraft.skills.Skills;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.world.tunnel.Tunnel;
import com.civilcraft.world.warp.Warp;
import java.util.List;
import java.util.function.ToDoubleFunction;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.BiomeTags;
import net.minecraft.tags.FluidTags;
import net.minecraft.world.entity.projectile.FishingHook;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.biome.Biomes;
import org.jspecify.annotations.Nullable;

/** Turns a bite on a bobber into a fish: reads the water, picks from the table, sizes it, hands it over and writes it in the book. */
public final class Catches {
	public static final ProfileKey<AnglerBook> BOOK = ProfileKey.of("angler_book", AnglerBook.class, AnglerBook::new);
	/** Most blocks of water counted under a bobber. */
	private static final int MAX_DEPTH = 40;
	/** What a skill level adds to the share of the way to the biggest, up to {@link #SKILL_SIZE_CAP}. */
	private static final double SKILL_SIZE_PER_LEVEL = 0.004;
	private static final double SKILL_SIZE_CAP = 0.3;
	private static final double[] RARITY_XP = {0, 20, 80, 250, 900, 2_000, 4_000};

	private Catches() {
	}

	public static AnglerBook book(ServerPlayer player) {
		return Profiles.of(player).get(BOOK);
	}

	/** Swaps every plain vanilla fish in a catch for one from the table. Junk, treasure and everything else stays. */
	static void replaceFish(ServerPlayer player, FishingHook hook, List<ItemStack> loot) {
		ServerLevel level = player.level();
		Tackle.Effects tackle = Tackles.effects(player);
		Shoals.Shoal shoal = Shoals.at(level, hook.position());
		Spot spot = spotAt(level, hook.blockPosition(), Skills.level(player, Skill.FISHING), shoal != null, tackle.depth());
		for (int i = 0; i < loot.size(); i++) {
			ItemStack old = loot.get(i);
			if (isPlainFish(old)) {
				ItemStack fresh = roll(player, spot, tackle::bias, tackle.size() + Shoals.sizeBonus(shoal));
				if (fresh != null) {
					loot.set(i, fresh);
				}
			}
		}
		Tines.bite(player, spot, loot);
	}

	private static boolean isPlainFish(ItemStack stack) {
		return stack.getCount() == 1 && stack.getComponentsPatch().isEmpty()
			&& (stack.is(Items.COD) || stack.is(Items.SALMON) || stack.is(Items.PUFFERFISH) || stack.is(Items.TROPICAL_FISH));
	}

	/** One catch for this player at this spot, already written in their book, or null when nothing can bite. */
	public static @Nullable ItemStack roll(ServerPlayer player, Spot spot, ToDoubleFunction<Fish> bias, double sizeBonus) {
		var random = player.getRandom();
		Fish fish = FishTable.pick(FishTable.pool(spot, bias), random.nextDouble());
		if (fish == null) {
			return null;
		}
		double bonus = Math.min(SKILL_SIZE_CAP, spot.level() * SKILL_SIZE_PER_LEVEL) + sizeBonus;
		Sizing.Size size = Sizing.roll(fish, random.nextDouble(), random.nextDouble(), bonus);
		landed(player, fish, size);
		return FishStack.of(fish, size);
	}

	/** Everything that follows a fish coming out of the water: the book, the XP and the line in the action bar. */
	public static void landed(ServerPlayer player, Fish fish, Sizing.Size size) {
		int ready = LogRewards.ready(book(player)).size();
		AnglerBook.Result result = book(player).record(fish, size);
		Profiles.of(player).markDirty();
		double xp = RARITY_XP[Math.min(RARITY_XP.length - 1, fish.rarity.ordinal())] * (0.5 + size.fraction());
		if (xp > 0) {
			Skills.addXp(player, Skill.FISHING, xp);
		}
		StringBuilder line = new StringBuilder(String.format("&#%06X", fish.rarity.color()) + fish.name + " &7" + Sizing.length(size.cm()) + ", " + Sizing.mass(size.grams()));
		if (result.first()) {
			line.append(" &a(new in the log)");
		} else if (result.record()) {
			line.append(" &d(your best)");
		}
		if (result.trophy()) {
			line.append(" &6Trophy");
			Sfx.playTo(player, SoundEvents.PLAYER_LEVELUP, 0.5f, 1.6f);
		}
		Txt.actionBar(player, line.toString());
		if (LogRewards.ready(book(player)).size() > ready) {
			FishLog.noteReady(player);
		}
	}

	/** What the water under a bobber is like. */
	public static Spot spotAt(ServerLevel level, BlockPos bobber, int fishingLevel, boolean shoal, int extraDepth) {
		int depth = 0;
		while (depth < MAX_DEPTH && level.getFluidState(bobber.below(depth)).is(FluidTags.WATER)) {
			depth++;
		}
		return new Spot(habitat(level, bobber), Math.max(1, depth + extraDepth), Hour.of(level.getOverworldClockTime()), Sky.of(level.isRaining(), level.isThundering()),
			Warp.percent(level, net.minecraft.world.phys.Vec3.atCenterOf(bobber)), Tunnel.copyNumber(level), fishingLevel, shoal);
	}

	private static Habitat habitat(ServerLevel level, BlockPos pos) {
		if (!level.canSeeSky(pos.above()) && pos.getY() < 50) {
			return Habitat.CAVE;
		}
		Holder<Biome> biome = level.getBiome(pos);
		if (biome.is(Biomes.SWAMP) || biome.is(Biomes.MANGROVE_SWAMP)) {
			return Habitat.SWAMP;
		}
		if (biome.is(BiomeTags.IS_JUNGLE)) {
			return Habitat.JUNGLE;
		}
		if (biome.is(Biomes.WARM_OCEAN) || biome.is(Biomes.LUKEWARM_OCEAN) || biome.is(Biomes.DEEP_LUKEWARM_OCEAN)) {
			return Habitat.WARM_SEA;
		}
		if (biome.is(Biomes.FROZEN_OCEAN) || biome.is(Biomes.DEEP_FROZEN_OCEAN) || biome.is(Biomes.FROZEN_RIVER) || biome.value().getBaseTemperature() <= 0.05f) {
			return Habitat.FROZEN;
		}
		if (biome.is(BiomeTags.IS_DEEP_OCEAN)) {
			return Habitat.DEEP_SEA;
		}
		return biome.is(BiomeTags.IS_OCEAN) || biome.is(BiomeTags.IS_BEACH) ? Habitat.SEA : Habitat.RIVER;
	}
}
