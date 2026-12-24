package com.civilcraft.fishing;

import com.civilcraft.core.data.JsonStore;
import com.civilcraft.core.player.Profiles;
import com.civilcraft.core.text.Txt;
import com.civilcraft.fishing.Water.Hour;
import com.civilcraft.fishing.Water.Sky;
import com.civilcraft.fishing.Water.Spot;
import com.civilcraft.gather.Gathering;
import com.civilcraft.items.CustomItems;
import com.civilcraft.skills.Skill;
import com.civilcraft.skills.Skills;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.world.protect.Protection;
import com.civilcraft.world.station.Dressing;
import com.civilcraft.world.station.Station;
import com.civilcraft.world.station.StationType;
import com.civilcraft.world.station.StationTypes;
import com.civilcraft.world.station.Stations;
import com.civilcraft.world.tunnel.Tunnel;
import com.civilcraft.world.warp.Warp;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import net.fabricmc.fabric.api.event.player.UseBlockCallback;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.FluidTags;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * Fish traps: set one in water and it fills a fish at a time while nobody is there. Right-click collects. Work is done in wall clock
 * time when somebody looks, so a trap costs nothing while it waits.
 */
public final class Traps {
	/** One fish waiting in a trap. */
	public static final class Held {
		public String fish = "";
		public int cm;
		public int grams;
		public int share;
	}

	public static final class Placed {
		public String id = "";
		public UUID owner;
		public String kind = TrapRules.Kind.REED.name();
		public long startMs;
		public List<Held> held = new ArrayList<>();
	}

	static final class Data {
		List<Placed> traps = new ArrayList<>();
	}

	private static final JsonStore<Data> STORE = JsonStore.open("fish_traps.json", Data.class, Data::new);
	/** Placed by players wherever there is water, so the Capitol has no anchor for it. */
	private static final String STATION = "fish_trap";
	private static StationType type;

	private Traps() {
	}

	public static void init() {
		type = StationTypes.register(StationType.of(STATION, "&bFish Trap")
			.block(Blocks.IRON_BARS)
			.prompt("Empty Trap")
			.dress((host, station) -> Dressing.label(host, 1.4, List.of(Txt.of("&b&lFish Trap"), Txt.of("&7Right-click to empty"))))
			.onUse(Traps::collect)
			.onPickUp(Traps::pickUp));
		UseBlockCallback.EVENT.register((player, level, hand, hit) -> {
			if (!(player instanceof ServerPlayer sp) || !(level instanceof ServerLevel world) || hand != InteractionHand.MAIN_HAND || sp.isSpectator()) {
				return InteractionResult.PASS;
			}
			TrapRules.Kind kind = TrapRules.Kind.byItem(String.valueOf(CustomItems.idOf(sp.getMainHandItem())));
			if (kind == null) {
				return InteractionResult.PASS;
			}
			BlockPos target = world.getFluidState(hit.getBlockPos()).is(FluidTags.WATER) ? hit.getBlockPos() : hit.getBlockPos().relative(hit.getDirection());
			if (!world.getFluidState(target).is(FluidTags.WATER) || !world.getFluidState(target.below()).is(FluidTags.WATER) || Stations.at(world, target) != null) {
				Txt.actionBar(sp, "&cA trap needs two blocks of still water.");
				return InteractionResult.SUCCESS;
			}
			if (!Protection.allow(sp, Protection.Action.PLACE, target)) {
				return InteractionResult.SUCCESS;
			}
			long owned = STORE.get().traps.stream().filter(t -> sp.getUUID().equals(t.owner)).count();
			if (owned >= TrapRules.MAX_PER_PLAYER) {
				Txt.actionBar(sp, "&cYou have " + TrapRules.MAX_PER_PLAYER + " traps out already.");
				return InteractionResult.SUCCESS;
			}
			sp.getMainHandItem().shrink(1);
			Placed placed = new Placed();
			placed.id = UUID.randomUUID().toString().substring(0, 8);
			placed.owner = sp.getUUID();
			placed.kind = kind.name();
			placed.startMs = System.currentTimeMillis();
			STORE.get().traps.add(placed);
			STORE.markDirty();
			Station station = Stations.place(type, world, target, sp.getDirection().getOpposite(), sp.getUUID());
			station.put("trap", placed.id);
			Sfx.play(world, Vec3.atCenterOf(target), SoundEvents.GENERIC_SPLASH, 0.8f, 1.2f);
			Txt.send(sp, "&bTrap set. &7It fills a fish every " + kind.intervalMs / 60_000 + " minutes and holds " + kind.capacity + ". Right-click it to empty it.");
			return InteractionResult.SUCCESS;
		});
	}

	private static @Nullable Placed byId(@Nullable String id) {
		for (Placed trap : STORE.get().traps) {
			if (trap.id.equals(id)) {
				return trap;
			}
		}
		return null;
	}

	private static void fill(Placed trap, ServerPlayer owner, ServerLevel level, BlockPos pos, long now) {
		TrapRules.Kind kind = TrapRules.Kind.valueOf(trap.kind);
		int made = TrapRules.made(kind, now - trap.startMs, trap.held.size());
		if (made <= 0) {
			return;
		}
		var random = owner.getRandom();
		int fishing = Skills.level(owner, Skill.FISHING);
		for (int i = 0; i < made; i++) {
			Spot spot = Catches.spotAt(level, pos, fishing, false, 0);
			spot = new Spot(spot.habitat(), spot.depth(), Hour.values()[random.nextInt(Hour.values().length)], Sky.CLEAR, Warp.percent(level, Vec3.atCenterOf(pos)), Tunnel.copyNumber(level), fishing, false);
			Fish fish = FishTable.pick(FishTable.pool(spot, f -> TrapRules.takes(kind, f) ? 1 : 0), random.nextDouble());
			if (fish == null) {
				continue;
			}
			Sizing.Size size = Sizing.roll(fish, random.nextDouble(), random.nextDouble(), 0);
			Held held = new Held();
			held.fish = fish.id;
			held.cm = size.cm();
			held.grams = size.grams();
			held.share = (int) Math.round(size.fraction() * 1000);
			trap.held.add(held);
		}
		trap.startMs = TrapRules.nextStart(kind, trap.startMs, now, made, trap.held.size());
		STORE.markDirty();
	}

	private static void collect(ServerPlayer player, Station station) {
		Placed trap = byId(station.get("trap"));
		if (trap == null || !(player.level() instanceof ServerLevel level)) {
			return;
		}
		if (!player.getUUID().equals(trap.owner)) {
			Txt.actionBar(player, "&cThis trap belongs to someone else.");
			return;
		}
		fill(trap, player, level, station.pos, System.currentTimeMillis());
		int taken = 0;
		AnglerBook book = Catches.book(player);
		for (Held held : trap.held) {
			Fish fish = FishCatalog.byId(held.fish);
			if (fish == null) {
				continue;
			}
			Sizing.Size size = new Sizing.Size(held.cm, held.grams, held.share / 1000.0);
			book.record(fish, size);
			Gathering.give(player, FishStack.of(fish, size));
			taken++;
		}
		trap.held.clear();
		STORE.markDirty();
		Profiles.of(player).markDirty();
		if (taken > 0) {
			Txt.send(player, "&bEmptied the trap: &f" + taken + (taken == 1 ? " fish" : " fish") + "&7.");
			Sfx.playTo(player, SoundEvents.FISHING_BOBBER_RETRIEVE, 0.8f, 1f);
		} else {
			Txt.actionBar(player, "&7Nothing in the trap yet.");
		}
	}

	private static void pickUp(ServerPlayer player, Station station) {
		Placed trap = byId(station.get("trap"));
		if (trap == null) {
			return;
		}
		if (player.level() instanceof ServerLevel level) {
			fill(trap, player, level, station.pos, System.currentTimeMillis());
		}
		for (Held held : trap.held) {
			Fish fish = FishCatalog.byId(held.fish);
			if (fish != null) {
				Gathering.give(player, FishStack.of(fish, new Sizing.Size(held.cm, held.grams, held.share / 1000.0)));
			}
		}
		STORE.get().traps.remove(trap);
		STORE.markDirty();
		Gathering.give(player, CustomItems.resolve(TrapRules.Kind.valueOf(trap.kind).itemId, 1));
	}

	/** The item for one trap, so the tooltip code and recipes can share the ids. */
	public static ItemStack item(TrapRules.Kind kind) {
		return CustomItems.resolve(kind.itemId, 1);
	}
}
