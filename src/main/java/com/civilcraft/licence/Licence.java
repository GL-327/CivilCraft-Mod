package com.civilcraft.licence;

import com.civilcraft.core.config.Config;
import com.civilcraft.core.Tasks;
import com.civilcraft.core.gui.Icon;
import com.civilcraft.core.gui.MainMenu;
import com.civilcraft.core.player.ProfileKey;
import com.civilcraft.core.player.Profiles;
import com.civilcraft.core.text.Txt;
import com.civilcraft.economy.Coins;
import com.civilcraft.economy.Reason;
import com.civilcraft.gather.GatherBlocks;
import com.civilcraft.gather.Gathering;
import com.civilcraft.items.CustomItems;
import com.civilcraft.items.ability.gather.Chain;
import com.civilcraft.items.ability.gather.Flood;
import com.civilcraft.items.ability.gather.Lodes;
import com.civilcraft.items.ability.gather.OreType;
import com.civilcraft.skills.Skills;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.world.protect.Protection;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.UUID;
import net.fabricmc.fabric.api.entity.event.v1.ServerPlayerEvents;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.FluidTags;
import net.minecraft.tags.ItemTags;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;

/**
 * The Mining Licence: a straight line of conveniences for people who mine a lot. MFLUX's survey desk issued extraction
 * kit and the records call the paperwork for it a licence. Grades open with blocks mined and a fee, and none of them
 * changes how much a block drops.
 */
public final class Licence {
	static final ProfileKey<LicenceData> DATA = ProfileKey.of("mining_licence", LicenceData.class, LicenceData::new);

	private static final int ORE_PING_RADIUS = 6;
	private static final int DARK = 4;
	private static final long TORCH_GAP = 100;
	private static final long TRIP_IDLE = 400;
	private static final long WARNING_GAP = 100;

	private static final Map<UUID, Long> TORCH_AT = new HashMap<>();
	private static final Map<UUID, Long> WARNED_AT = new HashMap<>();
	private static final Map<UUID, Long> PINGED_AT = new HashMap<>();
	private static final Map<UUID, Trip> TRIPS = new HashMap<>();

	private static final class Trip {
		final Map<String, Integer> found = new TreeMap<>();
		long last;
	}

	private Licence() {
	}

	public static void init() {
		Chain.init();
		MainMenu.add(12, Icon.of(Items.IRON_PICKAXE).name("&6Mining Licence").lore("&7Conveniences for people", "&7who mine a lot"), LicenceMenu::open);
		Gathering.BROKEN.register(Licence::broken);
		Gathering.HARVEST.register(Licence::veins);
		Gathering.HARVEST.register(Gathering.LATE, Licence::handle);
		Tasks.every(20, Licence::tick);
		Tasks.every(100, Licence::reports);
		ServerPlayerEvents.LEAVE.register(player -> {
			UUID id = player.getUUID();
			report(player);
			TORCH_AT.remove(id);
			WARNED_AT.remove(id);
			PINGED_AT.remove(id);
			TRIPS.remove(id);
		});
		com.civilcraft.core.player.Profiles.onLoad(profile -> Skills.takePebblePockets(profile, (pockets) -> {
			LicenceData data = profile.get(DATA);
			data.held = Math.max(data.held, 1);
			data.compact.add("cobblestone");
			pockets.forEach((id, count) -> data.pockets.merge(id, count, Integer::sum));
			profile.markDirty();
		}));
	}

	public static LicenceData data(ServerPlayer player) {
		return Profiles.of(player).get(DATA);
	}

	/** Takes up the next grade: it must be the next in line, past its mark and paid for. Returns why not, or null. */
	public static String take(ServerPlayer player, LicenceGrade grade) {
		if (!Config.get().licence) {
			return "The licence office is shut. Your grades are kept.";
		}
		LicenceData data = data(player);
		if (!LicenceMath.canTake(data, grade)) {
			return LicenceMath.next(data) != grade ? "The grades open in order." : "Mine " + Txt.num(grade.mark - data.mined) + " more blocks first.";
		}
		if (grade.fee > 0 && !Coins.take(player.getUUID(), grade.fee, Reason.LICENCE, "Mining Licence grade " + grade.number())) {
			return "The fee is " + Txt.num(grade.fee) + " coins in your purse.";
		}
		data.held = grade.number();
		Profiles.of(player).markDirty();
		return null;
	}

	private static void broken(Gathering.Broken broken) {
		ServerPlayer player = broken.player();
		LicenceData data = data(player);
		if (!broken.state().is(BlockTags.MINEABLE_WITH_PICKAXE)) {
			return;
		}
		data.mined++;
		Profiles.of(player).markDirty();
		if (!Config.get().licence) {
			return;
		}
		if (GatherBlocks.kindOf(broken.state()) == null) {
			leaveBehind(data, broken.drops());
		}
		ServerLevel level = player.level();
		BlockPos pos = broken.pos();
		long now = Tasks.tick();
		if (data.on(LicenceGrade.HAZARD_NOTICE) && now - WARNED_AT.getOrDefault(player.getUUID(), -WARNING_GAP) >= WARNING_GAP) {
			for (Direction direction : Direction.values()) {
				boolean lava = level.getFluidState(pos.relative(direction)).is(FluidTags.LAVA);
				if (lava || level.getFluidState(pos.relative(direction)).is(FluidTags.WATER)) {
					WARNED_AT.put(player.getUUID(), now);
					Txt.actionBar(player, lava ? "&cLava behind that block." : "&bWater behind that block.");
					Sfx.play(level, player.position(), SoundEvents.NOTE_BLOCK_BASS.value(), 0.6f, 0.6f);
					break;
				}
			}
		}
		if (data.on(LicenceGrade.PICK_ALERT) && now - WARNED_AT.getOrDefault(player.getUUID(), -WARNING_GAP) >= WARNING_GAP) {
			ItemStack tool = player.getMainHandItem();
			if (tool.isDamageableItem() && tool.getMaxDamage() - tool.getDamageValue() <= tool.getMaxDamage() / 10) {
				WARNED_AT.put(player.getUUID(), now);
				Txt.actionBar(player, "&eYour pick is nearly worn out.");
			}
		}
		if (data.on(LicenceGrade.TORCHES) && now - TORCH_AT.getOrDefault(player.getUUID(), -TORCH_GAP) >= TORCH_GAP) {
			torch(player, data, level, now);
		}
	}

	private static void torch(ServerPlayer player, LicenceData data, ServerLevel level, long now) {
		BlockPos feet = player.blockPosition();
		if (level.getMaxLocalRawBrightness(feet) > DARK || !level.getBlockState(feet).canBeReplaced()
			|| !Blocks.TORCH.defaultBlockState().canSurvive(level, feet) || !Protection.allow(player, Protection.Action.PLACE, feet)) {
			return;
		}
		Inventory pack = player.getInventory();
		for (int slot = 0; slot < pack.getContainerSize(); slot++) {
			ItemStack stack = pack.getItem(slot);
			if (stack.is(Items.TORCH) && CustomItems.idOf(stack) == null) {
				stack.shrink(1);
				level.setBlock(feet, Blocks.TORCH.defaultBlockState(), 3);
				TORCH_AT.put(player.getUUID(), now);
				return;
			}
		}
	}

	/** Sneak-break an ore and the ore joined to it goes too. */
	private static void veins(Gathering.Harvest harvest) {
		if (!Config.get().licence) {
			return;
		}
		ServerPlayer player = harvest.player();
		LicenceData data = data(player);
		if (!data.on(LicenceGrade.VEIN_MINING) || !player.isShiftKeyDown() || Chain.active() || !GatherBlocks.isOre(harvest.state())
			|| !player.getMainHandItem().is(ItemTags.PICKAXES)) {
			return;
		}
		ServerLevel level = player.level();
		Set<Block> family = OreType.family(OreType.key(harvest.state().getBlock()));
		List<BlockPos> vein = Flood.connected(harvest.pos(), LicenceMath.veinLimit(data), pos -> family.contains(level.getBlockState(pos).getBlock()));
		if (!vein.isEmpty()) {
			Chain.breakAll(player, null, vein, 1, false, state -> family.contains(state.getBlock()), pos -> {
			});
		}
	}

	/** After collections and fortune have seen the drops: what the player left behind, compacted, smelted and sent to the pack. */
	private static void handle(Gathering.Harvest harvest) {
		if (!Config.get().licence) {
			return;
		}
		ServerPlayer player = harvest.player();
		LicenceData data = data(player);
		if (data.held == 0) {
			return;
		}
		List<ItemStack> drops = harvest.drops();
		leaveBehind(data, drops);
		compact(player, data, drops);
		if (data.on(LicenceGrade.SMELTING)) {
			for (int i = 0; i < drops.size(); i++) {
				ItemStack drop = drops.get(i);
				String ingot = plain(drop) ? LicenceMath.SMELTED.get(path(drop)) : null;
				Item item = ingot == null ? null : BuiltInRegistries.ITEM.getOptional(net.minecraft.resources.Identifier.withDefaultNamespace(ingot)).orElse(null);
				if (item != null) {
					drops.set(i, new ItemStack(item, drop.getCount()));
				}
			}
		}
		if (harvest.kind() == Gathering.Kind.MINING && data.on(LicenceGrade.HAUL_REPORT)) {
			Trip trip = TRIPS.computeIfAbsent(player.getUUID(), id -> new Trip());
			trip.last = Tasks.tick();
			for (ItemStack drop : drops) {
				trip.found.merge(drop.getHoverName().getString(), drop.getCount(), Integer::sum);
			}
		}
		if (data.on(LicenceGrade.PACK_DROPS)) {
			for (ItemStack drop : drops) {
				Gathering.give(player, drop.copy());
			}
			drops.clear();
		}
	}

	private static void leaveBehind(LicenceData data, List<ItemStack> drops) {
		if (data.on(LicenceGrade.LEAVE_BEHIND) && !data.leaveBehind.isEmpty()) {
			drops.removeIf(drop -> plain(drop) && data.leaveBehind.contains(path(drop)));
		}
	}

	private static void compact(ServerPlayer player, LicenceData data, List<ItemStack> drops) {
		if (!data.holds(LicenceGrade.COMPACTING) || data.compact.isEmpty()) {
			return;
		}
		for (Iterator<ItemStack> it = drops.iterator(); it.hasNext();) {
			ItemStack drop = it.next();
			String compacted = plain(drop) && data.compact.contains(path(drop)) ? LicenceMath.COMPACTABLE.get(path(drop)) : null;
			if (compacted == null || !CustomItems.exists(compacted)) {
				continue;
			}
			it.remove();
			for (int made = LicenceMath.compact(data, compacted, drop.getCount()); made > 0; made--) {
				Gathering.give(player, CustomItems.stack(compacted, 1));
			}
		}
	}

	private static boolean plain(ItemStack stack) {
		return CustomItems.idOf(stack) == null;
	}

	private static String path(ItemStack stack) {
		return BuiltInRegistries.ITEM.getKey(stack.getItem()).getPath();
	}

	private static void tick() {
		if (!Config.get().licence) {
			return;
		}
		long now = Tasks.tick();
		for (ServerPlayer player : Tasks.server().getPlayerList().getPlayers()) {
			if (!player.getMainHandItem().is(ItemTags.PICKAXES)) {
				continue;
			}
			LicenceData data = data(player);
			ServerLevel level = player.level();
			BlockPos feet = player.blockPosition();
			if (data.on(LicenceGrade.DEPTH_READOUT) && !level.canSeeSky(feet)) {
				Txt.actionBar(player, "&7Y &f" + feet.getY() + " &8| &7Light &f" + level.getMaxLocalRawBrightness(feet));
			}
			if (data.on(LicenceGrade.ORE_PING) && now - PINGED_AT.getOrDefault(player.getUUID(), -100L) >= 60) {
				List<BlockPos> ores = Lodes.find(level, feet, ORE_PING_RADIUS, GatherBlocks::isOre);
				if (!ores.isEmpty()) {
					PINGED_AT.put(player.getUUID(), now);
					BlockState nearest = level.getBlockState(ores.get(0));
					Txt.actionBar(player, "&6Ore close by: &f" + nearest.getBlock().getName().getString());
					Sfx.play(level, player.position(), SoundEvents.NOTE_BLOCK_CHIME.value(), 0.4f, 1.4f);
				}
			}
		}
	}

	private static void reports() {
		long now = Tasks.tick();
		for (ServerPlayer player : Tasks.server().getPlayerList().getPlayers()) {
			Trip trip = TRIPS.get(player.getUUID());
			if (trip != null && now - trip.last >= TRIP_IDLE) {
				report(player);
			}
		}
	}

	private static void report(ServerPlayer player) {
		Trip trip = TRIPS.remove(player.getUUID());
		if (trip == null || trip.found.isEmpty() || player.hasDisconnected()) {
			return;
		}
		List<String> parts = new ArrayList<>();
		trip.found.forEach((name, count) -> parts.add(Txt.num(count) + " " + name));
		Txt.send(player, "&7Haul: &f" + String.join("&7, &f", parts) + "&7.");
	}
}
