package com.civilcraft.world.copies.kinds;

import static com.civilcraft.stats.Stat.CRIT_CHANCE;
import static com.civilcraft.stats.Stat.CRIT_DAMAGE;
import static com.civilcraft.stats.Stat.DAMAGE;
import static com.civilcraft.stats.Stat.DEFENSE;
import static com.civilcraft.stats.Stat.HEALTH;
import static com.civilcraft.stats.Stat.INTELLIGENCE;
import static com.civilcraft.stats.Stat.SPEED;
import static com.civilcraft.stats.Stat.STRENGTH;

import com.civilcraft.core.Ids;
import com.civilcraft.core.Tasks;
import com.civilcraft.core.text.Txt;
import com.civilcraft.items.ItemKind;
import com.civilcraft.items.Ability;
import com.civilcraft.items.Trigger;
import com.civilcraft.items.ability.slayer.Gear;
import com.civilcraft.mobs.Loot;
import com.civilcraft.mobs.MobType;
import com.civilcraft.mobs.look.Look;
import com.civilcraft.stats.Vitals;
import com.civilcraft.stats.damage.Damage;
import com.civilcraft.stats.damage.Hit;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Scene;
import com.civilcraft.vfx.SceneVfx;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Telegraph;
import com.civilcraft.vfx.Viewers;
import com.civilcraft.vfx.Xf;
import com.civilcraft.world.copies.Acts;
import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.Copy;
import com.civilcraft.world.copies.CopyBoss;
import com.civilcraft.world.copies.CopySites;
import com.civilcraft.world.copies.Kit;
import com.civilcraft.world.copies.Letter;
import com.civilcraft.world.copies.Rigging;
import com.civilcraft.world.copies.land.Ground;
import com.civilcraft.world.copies.land.Land;
import com.civilcraft.world.copies.piece.FlightLand;
import com.civilcraft.world.copies.piece.Machine;
import com.civilcraft.world.copies.piece.SetPiece;
import com.civilcraft.world.structure.SiteLoot;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.player.UseBlockCallback;
import net.minecraft.core.BlockPos;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.particles.TrailParticleOption;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.Filterable;
import net.minecraft.world.Container;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.component.WrittenBookContent;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LecternBlock;
import net.minecraft.world.level.block.entity.LecternBlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * Copy F12, The First Flight. Subject: one flight feather, dropped over the pass in E-12. The void made the one thing that a feather is
 * for: a grey beach in the shape of it, a wind that has never let up and a machine of cloth and wire that is always just leaving the
 * ground. The one thing only this copy does is that nothing in it falls properly. {@link OneGust} is the wind and the falling,
 * {@link FlightSight} what each person sees of the machine and {@link Headwind} what the wind is like when it means it.
 */
public final class FirstFlight extends Copy {
	static final String ARMOUR = "flight_box_kite";
	private static final String[] PARTS = {"rail_flat", "combed_dunes", "great_dune", "high_faces", "grey_surf"};
	private static final int SAND = 0xD2CCBE, PALE = 0xF2EEE4, SPRUCE = 0xB08A54, STEEL = 0x9AA6B4, COPPER = 0xD88A58;
	private static final Identifier HANG = Ids.of("flight_hang");
	static @Nullable FirstFlight COPY;
	/** The land that was made last. */
	private static volatile @Nullable FlightLand land;
	private static boolean hooked;
	private static MobType moult, tryer, ballast, body;
	private static volatile List<Nook> nooks = List.of();
	private static @Nullable FlightLand nooksOf;
	/** Until when somebody has their twelve seconds, and what the charms keep count of. */
	private static final Map<UUID, Long> TWELVE = new HashMap<>();
	private static final Map<UUID, Course> COURSES = new HashMap<>();
	private static final Map<UUID, Integer> LANDED = new HashMap<>();

	/** Which way somebody has been going and for how long. */
	private static final class Course {
		private Vec3 way = Vec3.ZERO, was = Vec3.ZERO;
		private int seconds, stood;
	}

	public FirstFlight() {
		super(Letter.F, 12, "The First Flight", 0xD9DEE4);
		COPY = this;
	}

	@Override
	public String subject() {
		return "one flight feather, dropped over the pass in E-12";
	}

	@Override
	public String arrival() {
		return "Reading: windy. Cold sand, warm oil and a noise like somebody holding their breath.";
	}

	@Override
	public List<String> biomes() {
		return List.of(PARTS);
	}

	@Override
	public List<String> rock() {
		return List.of("cc:flight_pan");
	}

	@Override
	public String bossPlace() {
		return "flight_windbreak";
	}

	/** It is on the one beach where the big dune is behind you and the sea in front, and nowhere else. */
	@Override
	public int bossRooms() {
		return 0;
	}

	@Override
	public List<Stand> bossStands() {
		return stand(List.of(FlightLand.LAIR));
	}

	/** Everything here is drawn looking into the wind and there is only one wind, so each place stands where it belongs and the right way round. */
	@Override
	public List<Stand> stands() {
		return stand(FlightLand.PLACES);
	}

	private static List<Stand> stand(List<FlightLand.Place> places) {
		FlightLand l = land;
		return l == null ? List.of() : places.stream().map(place -> {
			BlockPos at = l.at(place.c(), 0, place.s());
			return new Stand(place.name(), at.getX(), at.getZ(), 0);
		}).toList();
	}

	@Override
	public @Nullable BlockPos postSite(CopySites sites) {
		CopySites.Placed shed = sites.standing("flight_shed");
		return shed == null ? super.postSite(sites) : shed.zone("post");
	}

	@Override
	public Land land(long seed, Ground original) {
		int[] at = SetPiece.spot(seed, 15, 60, 400);
		FlightLand made = new FlightLand(seed, at[0], at[1], palette());
		land = made;
		return made;
	}

	private static FlightLand.Palette palette() {
		String[] ores = {"cc:flight_barbsilver_ore", "cc:flight_quillstone_ore", "cc:flight_liftcopper_ore", "cc:flight_spar_gold_ore"};
		return new FlightLand.Palette(Blk.of("cc:flight_sand"), Blk.of("cc:flight_shaft"), Blk.of("cc:flight_black_sand"), Blk.of("cc:flight_shade"), Blk.of("cc:flight_wet"), Blk.of("cc:flight_pan"), whole -> Rigging.half(whole, false),
			Rigging.wisp(false), Rigging.wisp(true), rank -> Blk.of(ores[rank]), new Machine.Palette(Blk.of("cc:flight_vane"), Blk.of("cc:flight_covert"), Blk.of("cc:flight_tip"), whole -> Rigging.half(whole, false), whole -> Rigging.half(whole, true),
				Rigging::wire, Rigging::rope, Rigging::grip, Rigging.blade()));
	}

	@Override
	public @Nullable BlockPos arrivalHint() {
		FlightLand l = land;
		return l == null ? null : new BlockPos(l.x, 0, l.z + FlightLand.AHEAD);
	}

	@Override
	public void beheld(ServerPlayer spectator, ServerLevel level) {
		FlightLand l = land;
		if (l != null) {
			OneGust.wake(level, l);
		}
	}

	@Override
	public void breathe(ServerPlayer player, ServerLevel level) {
		FlightLand l = land;
		if (l == null) {
			return;
		}
		beheld(player, level);
		nooks(player, level, l);
		wrong(player, level, l);
	}

	/** Now and then something here is not as it was a moment ago. */
	private static void wrong(ServerPlayer player, ServerLevel level, FlightLand l) {
		Vec3 m = l.measure(player.position());
		int roll = level.getRandom().nextInt(900);
		if (roll == 0 && m.x > -210 && m.x < 210 && m.z > -140 && m.z < 330) {
			FlightSight.bird(player);
		} else if (roll < 3 && Math.abs(m.z) < 60 && m.x > -120 && m.x < 1000) {
			FlightSight.cheer(player, l);
		} else if (roll == 3 && m.x > -520 && m.x < 1200) {
			FlightSight.aloft(player);
			OneGust gust = OneGust.of(level);
			if (gust != null) {
				gust.still(FlightSight.SECOND);
			}
			Acts.sound(level, player.position(), "block.conduit.deactivate", 0.8, 0.5);
		}
	}

	// what was left lying about

	/** A box or two and a stand for a book in one spot, and what is in them. */
	private record Nook(BlockPos low, BlockPos high, String loot, String title, List<String> pages) {
	}

	private static List<Nook> nooks(FlightLand l) {
		if (nooksOf == l) {
			return nooks;
		}
		List<Nook> made = new ArrayList<>();
		for (Machine.Store store : l.stores()) {
			made.add(new Nook(store.at(), store.at(), "flight_" + store.lot(), "", List.of()));
		}
		made.add(new Nook(l.machine.stand(), l.machine.stand(), "", "Please Do Not Lie Down", List.of(
			"This is where he lay. On his front, with his hips in the frame and a stick in his left hand. The cloth is still pressed. It is still warm.",
			"What he held in the other hand is in the hollow in front. It is a flight feather and it came from a pass in E-12, and it fell for a good while before anybody caught it.",
			"The copying looked at a feather and asked itself what it was for. Then it made one of everything that is needed for that and left out the ground.",
			"Several of us have lain down here. There is nothing to it. You look along the wing and after a bit you hear yourself ask for a push.")));
		made.add(new Nook(l.landingBook(), l.landingBook(), "", "Landing Party", List.of(
			"DAY 1. Worked out where it is going to come down. Drew a ring. Put mats round it. Cake.",
			"DAY 2. The ring has sunk in. We did not dig that. It goes down a long way and there is a draught coming up out of it. Moved the mats back a bit.",
			"DAY 9. Not down yet. Fresh cake.",
			"DAY 40. It has been a hand's breadth off the ground for forty days. Somebody said that perhaps it is landing and this is how long it takes. Nobody spoke to him at supper.",
			"DAY 41. He has a point.")));
		made.add(new Nook(l.towerBook(), l.towerBook(), "", "Five Stools", List.of(
			"Five people saw it. That is what the stools are for. They were here before we were and so were the dents in them.",
			"The weight goes up the tower, the rope goes round the wheel, somebody lets go and the weight pulls the machine along the rail. That was the idea.",
			"Somebody let go. The weight has been on its way down ever since, and the wind has got hold of it. Do not stand behind it if it ever stops.")));
		nooksOf = l;
		nooks = List.copyOf(made);
		return nooks;
	}

	/** Puts the books on the stands and fills the boxes the first time somebody comes near. A changed block deep down remembers it. */
	private static void nooks(ServerPlayer player, ServerLevel level, FlightLand l) {
		for (Nook nook : nooks(l)) {
			BlockPos at = nook.low;
			if (!at.closerToCenterThan(player.position(), 40) || !level.hasChunkAt(at)) {
				continue;
			}
			BlockPos sign = new BlockPos(at.getX(), level.getMinY() + 1 + (at.getY() & 15), at.getZ());
			if (level.getBlockState(sign).is(Blocks.PACKED_MUD)) {
				continue;
			}
			level.setBlock(sign, Blocks.PACKED_MUD.defaultBlockState(), Block.UPDATE_CLIENTS);
			BlockState state = level.getBlockState(at);
			if (state.is(Blocks.LECTERN) && !nook.pages.isEmpty() && level.getBlockEntity(at) instanceof LecternBlockEntity block) {
				block.setBook(book(nook.title, nook.pages));
				level.setBlock(at, state.setValue(LecternBlock.HAS_BOOK, true), Block.UPDATE_ALL);
			} else if (state.is(Blocks.BARREL) && level.getBlockEntity(at) instanceof Container box && box.isEmpty()) {
				SiteLoot.fill(box, nook.loot, nook.loot, level.getRandom());
			}
		}
	}

	private static ItemStack book(String title, List<String> pages) {
		ItemStack stack = new ItemStack(Items.WRITTEN_BOOK);
		List<Filterable<Component>> text = pages.stream().map(page -> Filterable.passThrough((Component) Component.literal(page))).toList();
		stack.set(DataComponents.WRITTEN_BOOK_CONTENT, new WrittenBookContent(Filterable.passThrough(title), "unsigned", 0, text, true));
		return stack;
	}

	/** The camera by the rail has one plate in it. */
	private static void hookCamera() {
		UseBlockCallback.EVENT.register((player, world, hand, hit) -> {
			FlightLand l = land;
			if (hand != InteractionHand.MAIN_HAND || l == null || !(world instanceof ServerLevel level) || !(player instanceof ServerPlayer who) || COPY == null || OneGust.of(level) == null || !l.machine.camera(hit.getBlockPos())) {
				return InteractionResult.PASS;
			}
			if (Acts.every(who, "flight_camera", 60)) {
				Vec3 at = Vec3.atCenterOf(hit.getBlockPos());
				Acts.sound(level, at, "block.tripwire.click_on", 1, 1.4);
				level.sendParticles(ParticleTypes.CLOUD, at.x, at.y + 1, at.z, 12, 0.3, 0.2, 0.3, 0.05);
				Txt.actionBar(who, "&7The plate has been exposed already. &fIt shows the rail, the sand and nobody.");
			}
			return InteractionResult.SUCCESS;
		});
	}

	// content

	@Override
	protected void content(Kit kit) {
		Acts act = kit.acts();
		Rigging.register();
		if (!hooked) {
			hooked = true;
			OneGust.hook();
			ServerLifecycleEvents.SERVER_STOPPED.register(server -> OneGust.forget());
			Headwind.hook();
			hookCamera();
		}
		kit.block("flight_sand", "Cold Sand", 0.5, 0, "It has been falling since before there was a sea here, and it is nearly down.");
		kit.block("flight_shaft", "Shell Line", 0.6, 0, "Ground shell, packed hard. There is one line of it from end to end of the beach. From high enough up it is the middle of something.");
		kit.block("flight_black_sand", "Heavy Sand", 0.5, 0, "What is left when the wind has taken its pick. It is the only thing here that knows how to lie down.");
		kit.block("flight_shade", "Shaded Sand", 0.5, 0, "There is nothing wrong with it. It has never had the sun on it and has stopped asking.");
		kit.block("flight_wet", "Wet Sand", 0.5, 0, "The sea was here a moment ago. The sky is still lying in it.");
		kit.block("flight_pan", "Old Fall", 1.4, 0, "Sand that came all the way down once and turned to stone. It is rather proud of that.");
		kit.block("flight_vane", "Pale Vane", 0.6, 0, "Cloth, by the look of it. By the feel of it every thread has small hooks and holds on to the next one.");
		kit.block("flight_covert", "Covert Cloth", 0.6, 0, "The softer stuff from underneath, where the wing meets whatever a wing is fastened to.");
		kit.block("flight_tip", "Dark Vane", 0.6, 0, "From the ends of the wings. Birds have it dark there because it wears better. The copying took their word for it.");
		kit.block("flight_plan", "Blue Paper", 0.6, 0, "Drawing paper, as thick as an arm. Whoever ruled it left a great deal of room for things that went wrong.");
		kit.block("flight_line", "White Line", 0.6, 0, "Part of a drawing. From this close nobody can say of what.");
		kit.ore("flight_barbsilver", "Barbsilver", 0, 0, 200, 0, Items.RAW_IRON, "Silver in threads that all lie one way. Stroke it against them and it makes a small noise.");
		kit.ore("flight_quillstone", "Quillstone", 1, -20, 160, 0, Items.RAW_IRON, "It is hollow all the way down and weighs what a biscuit weighs. There is air in it from somewhere high up.");
		kit.ore("flight_liftcopper", "Liftcopper", 2, -50, 110, 0, Items.RAW_COPPER, "Put it down and it is a finger's breadth over the table. Press on it and it waits until you let go.");
		kit.ore("flight_spar_gold", "Spar Gold", 3, -64, 60, 3, Items.RAW_GOLD, "Long straight splints of it with a grain like spruce. It bends a good way before it says anything.");
		kit.part("flight_held_breath", "Held Breath", Items.PHANTOM_MEMBRANE, "What there was left of the gust when it stopped. It is folded very small. Do not let go of the corner.");

		armour(kit, act);
		weapons(kit, act);

		kit.tool(ItemKind.PICKAXE, "flight_beak_pick", "Gull Pick", "It has the curve of a beak and the same outlook. If something is shiny it is coming along.", null, STRENGTH, 14);
		kit.tool(ItemKind.TOOL_AXE, "flight_spar_hatchet", "Spar Hatchet", "For making a long piece of spruce thinner without making it shorter. The shavings from it have still not landed.", null, STRENGTH, 12);
		kit.tool(ItemKind.SHOVEL, "flight_runner_shovel", "Runner Shovel", "One of the runners off a machine that did not get as far as this one. It has had a lot of practice with sand.", null, DEFENSE, 14);
		kit.tool(ItemKind.HOE, "flight_dune_comb", "Dune Comb", "Eleven teeth, an inch apart. Somebody must have done the whole beach with it and gone over it again.", null, HEALTH, 22);
		kit.tool(ItemKind.FISHING_ROD, "flight_kite_line", "Kite Line", "Six hundred feet of line and a stick to wind it on. There was a kite on it. By now there is something else.", null, INTELLIGENCE, 20);

		kit.charm("flight_trim_tab", "Trim Tab", Items.FEATHER, "A strip of tin that was bent a little to make a machine go straight. It goes straight. It has opinions about where.",
			"Each second you keep going the same way is worth 18 more Strength, up to 90. Turn off or stop and it begins again.", player -> {
				Course on = course(player);
				if (on.seconds > 0) {
					act.buff(player, "flight_trim_tab", 1.5, STRENGTH, 18 * Math.min(5, on.seconds));
				}
			}, STRENGTH, 15, SPEED, 5);
		kit.charm("flight_ground_peg", "Ground Peg", Items.IRON_NUGGET, "One of forty. They went in for good and every one of them is a hand's breadth further out in the morning.",
			"Stand still for two seconds and you are pegged down. That is 85 more Defense, and the wind of a certain beach lets you be until you move.", player -> {
				Course on = course(player);
				if (on.stood >= 2) {
					act.buff(player, "flight_ground_peg", 1.5, DEFENSE, 85);
				}
			}, DEFENSE, 15, HEALTH, 30);
		kit.food("flight_dropped_egg", "Dropped Egg", Items.EGG, "It rolled off a shelf in the shed a good while ago and has not got to the floor yet. It is hard boiled by now, from the waiting.", "Eat",
			"Heals 24% of your health. For ten seconds you come down slowly.", 40, player -> {
				Acts.heal(player, 0.24);
				Acts.effect(player, MobEffects.SLOW_FALLING, 10, 0);
			}, "minecraft:egg", 1);
		kit.food("flight_station_biscuit", "Station Biscuit", Items.COOKIE, "From the boat house. It is meant to keep somebody alive in an open boat for three days. It does that by being no fun at all.", "Eat",
			"Heals 12% of your health and gives 70 more Defense for 45 seconds.", 30, player -> {
				Acts.heal(player, 0.12);
				act.buff(player, "flight_station_biscuit", 45, DEFENSE, 70);
			}, "minecraft:wheat", 3);
		kit.odd("flight_stopwatch", "Twelve Seconds", Items.CLOCK, "A stopwatch. It was started once, it was stopped at twelve and nobody has had the heart to set it back.",
			Kit.click("The Same Twelve", 60, 75, "For twelve seconds you fly the way you look, up as well. After that you do not. Crouch to stop early. You come down softly.", FirstFlight::fly));

		creatures(kit);
		sites(kit);
	}

	/** Keeps count of which way somebody goes, once a second. */
	private static Course course(ServerPlayer player) {
		Course on = COURSES.computeIfAbsent(player.getUUID(), id -> new Course());
		long now = player.level().getGameTime();
		if (LANDED.getOrDefault(player.getUUID(), 0) == (int) (now / 10)) {
			return on;
		}
		LANDED.put(player.getUUID(), (int) (now / 10));
		Vec3 went = player.position().subtract(on.was).multiply(1, 0, 1);
		on.was = player.position();
		if (went.length() < 0.35 || went.length() > 60) {
			on.stood++;
			on.seconds = 0;
			on.way = Vec3.ZERO;
			return on;
		}
		on.stood = 0;
		Vec3 way = went.normalize();
		on.seconds = on.way.lengthSqr() > 0 && on.way.dot(way) > 0.82 ? on.seconds + 1 : 0;
		on.way = way;
		return on;
	}

	/** How much more somebody is lifted when the air climbs. The planes on the back catch more of it. */
	static double lift(ServerPlayer player) {
		return Gear.setForm(player, ARMOUR) > 0 ? 1.12 : 1;
	}

	private static void armour(Kit kit, Acts act) {
		kit.armour(ARMOUR, "Box Kite", new String[] {"Barb Visor", "Strutted Planes", "Braced Breeches", "Runner Boots"}, 0xEAE3D2, 1.0,
				"Two planes of pale cloth on struts, one over the other, with wire crossed over the chest to keep them there. The visor is a fan of grey barbs. Down the back is a short length of rail, for luck or in case.",
				HEALTH, 40, SPEED, 6, STRENGTH, 10)
			.two("In Trim. +45 Defense and +15 Strength.", DEFENSE, 45, STRENGTH, 15)
			.four("Under Canvas. Hold a jump in the air and you glide the way you look, anywhere. Each second off the ground is worth 28 Strength, at most 112. You keep it for four seconds after you land.", HEALTH, 60)
			.always(player -> {
				int air = air(player);
				if (air > 0) {
					act.buff(player, "flight_under_canvas", 4.2, STRENGTH, 28 * Math.min(4, air));
				}
			})
			.on(1, Ability.of("Folds", Trigger.SNEAK_RIGHT_CLICK, "With the whole set worn and your feet off the ground you fold the planes and come down like a stone. Everything within seven blocks of where you land takes 280 and is thrown up.", use -> {
				ServerPlayer player = use.player();
				if (Gear.setForm(player, ARMOUR) <= 0 || player.onGround()) {
					return false;
				}
				fold(player, act);
				return true;
			}).cooldown(7)).winged().make();
	}

	/** Seconds somebody in the whole set has been off the ground. While a jump is held they are carried. */
	private static int air(ServerPlayer player) {
		UUID id = player.getUUID();
		if (player.onGround() || player.isInWater() || player.getAbilities().flying) {
			AIR.remove(id);
			return 0;
		}
		return AIR.merge(id, 1, Integer::sum);
	}

	private static final Map<UUID, Integer> AIR = new HashMap<>();

	/** Lets somebody in the whole set glide wherever they are. In the copy the wind does that itself. */
	static void glide(ServerPlayer player) {
		if (Gear.setForm(player, ARMOUR) <= 0 || player.onGround() || !player.getLastClientInput().jump() || player.getAbilities().flying || player.isFallFlying() || player.isInWater() || player.isPassenger() || player.getKnownMovement().y > 0.1 || twelve(player)
			|| OneGust.of(player.level()) != null) {
			return;
		}
		Vec3 look = player.getLookAngle(), flat = look.multiply(1, 0, 1).normalize();
		double dive = Math.clamp(-look.y, 0, 0.9), speed = 0.42 + 0.35 * dive;
		Vec3 is = player.getKnownMovement(), be = new Vec3(is.x + (flat.x * speed - is.x) * 0.2, Math.max(-0.11 - 0.55 * dive, is.y * 0.6 - 0.02), is.z + (flat.z * speed - is.z) * 0.2);
		player.connection.send(new ClientboundSetEntityMotionPacket(player.getId(), be));
		player.resetFallDistance();
		player.connection.resetFlyingTicks();
	}

	private static void fold(ServerPlayer player, Acts act) {
		ServerLevel level = player.level();
		boolean[] done = {false};
		Acts.sound(player, "item.armor.equip_elytra", 1.4, 0.6);
		for (int i = 0; i < 40; i++) {
			Tasks.later(1 + i, () -> {
				if (done[0] || !player.isAlive() || player.level() != level) {
					return;
				}
				player.resetFallDistance();
				if (!player.onGround()) {
					player.setDeltaMovement(player.getDeltaMovement().x * 0.4, -1.5, player.getDeltaMovement().z * 0.4);
					player.connection.send(new ClientboundSetEntityMotionPacket(player));
					return;
				}
				done[0] = true;
				Vec3 at = player.position();
				for (LivingEntity each : Gear.nearby(level, at, 7, Gear.enemies(player))) {
					act.strike(player, each, 280);
					if (!Gear.resistsControl(each)) {
						each.setDeltaMovement(each.getDeltaMovement().multiply(0.2, 0, 0.2).add(0, 0.8, 0));
						each.needsSync = true;
					}
				}
				Sfx.circle(level, at.add(0, 0.2, 0), 5, new BlockParticleOption(ParticleTypes.BLOCK, Blk.of("cc:flight_sand")), 60);
				Sfx.circle(level, at.add(0, 0.2, 0), 2.5, ParticleTypes.CLOUD, 24);
				Acts.sound(level, at, "entity.breeze.wind_burst", 1.6, 0.6);
				Acts.sound(level, at, "block.wood.break", 1.4, 0.6);
			});
		}
	}

	private static void weapons(Kit kit, Acts act) {
		kit.gear("flight_long_feather", "The Long Feather", ItemKind.SPEAR, true, "One flight feather, as long as you are, with an edge on every barb. It was dropped. It has not made up its mind yet about landing.",
			List.of(Kit.click("Leave the Ground", 60, 8, "You and the feather go fourteen blocks the way you look, up as well. Everything you pass takes 340 and hangs in the air for a second and a half.", player -> ride(player, act))),
			DAMAGE, 218, STRENGTH, 92, CRIT_CHANCE, 20, CRIT_DAMAGE, 66);
		kit.gear("flight_one_blade", "One Blade of Two", ItemKind.SWORD, false, "Three boards glued together and shaped by eye, and better than anything anybody had ever worked out. The other one is still on the machine.",
			List.of(Kit.click("Turn It Over", 55, 10, "You turn with it for a second and a half and it takes you four blocks up. Everything within five blocks takes 78 five times.", player -> turn(player, act))),
			DAMAGE, 202, STRENGTH, 86, CRIT_DAMAGE, 50);
		kit.gear("flight_peg_mallet", "Peg Mallet", ItemKind.MACE, false, "They put in forty pegs with this to hold one machine still. The machine did not move at all. The beach did, a little.",
			List.of(Kit.click("Hold It Down", 60, 10, "A peg goes in where you look, within 18. Everything within five blocks takes 190 and is on a short rope for four seconds. When the rope is taken in it takes 190 more.", player -> peg(player, act))),
			DAMAGE, 200, STRENGTH, 94, DEFENSE, 20);
		kit.gear("flight_rib_bow", "Rib Bow", ItemKind.BOW, false, "Two ribs of a wing and the wire that was between them. It hardly shoots at all. It lets go.",
			List.of(Kit.swing("Seven in the Air", 50, 8, "Seven shafts hang in the air beside you for a moment. Then each goes to an enemy within 30 blocks for 130, wherever it is by then.", player -> seven(player, act))),
			DAMAGE, 202, STRENGTH, 90, CRIT_CHANCE, 15, CRIT_DAMAGE, 55);
		kit.gear("flight_cup_staff", "Cup Counter", ItemKind.STAFF, false, "Four cups on a cross and a small wheel that counts. It says how far the wind has gone. By this one it has not left yet.",
			List.of(Kit.click("Take a Reading", 60, 9, "A whirl stands where you look, within 24, for three seconds. It draws in everything within six blocks and holds it up for 85 every half second. At the end it lets go for 260.", player -> whirl(player, act))),
			DAMAGE, 85, INTELLIGENCE, 226);
	}

	/** Leaves somebody hanging for a while where they are. What cannot be held is let be. */
	private static void hang(LivingEntity who, int ticks) {
		if (Gear.resistsControl(who)) {
			return;
		}
		AttributeInstance heavy = who.getAttribute(Attributes.GRAVITY);
		if (heavy == null) {
			return;
		}
		heavy.addOrUpdateTransientModifier(new AttributeModifier(HANG, -0.985, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL));
		who.setDeltaMovement(who.getDeltaMovement().x * 0.2, 0.3, who.getDeltaMovement().z * 0.2);
		who.needsSync = true;
		who.resetFallDistance();
		Tasks.later(ticks, () -> heavy.removeModifier(HANG));
	}

	private static void ride(ServerPlayer player, Acts act) {
		ServerLevel level = player.level();
		Vec3 way = player.getLookAngle();
		Set<LivingEntity> met = new HashSet<>();
		Acts.sound(player, "entity.breeze.jump", 1.2, 0.8);
		Acts.sound(player, "item.trident.riptide_1", 0.9, 1.1);
		for (int i = 0; i < 11; i++) {
			boolean last = i == 10;
			Tasks.later(1 + i, () -> {
				if (!player.isAlive() || player.level() != level) {
					return;
				}
				player.setDeltaMovement(way.scale(last ? 0.35 : 1.35).add(0, 0.05, 0));
				player.connection.send(new ClientboundSetEntityMotionPacket(player));
				player.resetFallDistance();
				Vec3 at = player.position().add(0, 0.9, 0);
				for (LivingEntity each : Gear.nearby(level, at, 2.6, Gear.enemies(player))) {
					if (met.add(each)) {
						act.strike(player, each, 340);
						hang(each, 30);
						Acts.sound(level, each.position(), "entity.player.attack.sweep", 1.2, 1.2);
					}
				}
				level.sendParticles(new TrailParticleOption(at.subtract(way.scale(5)), PALE, 14), at.x, at.y, at.z, 5, 0.3, 0.4, 0.3, 0);
			});
		}
		Tasks.later(14, () -> Acts.effect(player, MobEffects.SLOW_FALLING, 3, 0));
	}

	private static void turn(ServerPlayer player, Acts act) {
		ServerLevel level = player.level();
		Scene scene = Scene.on(player).budget(SceneVfx.Kind.COSMETIC, 1);
		var blade = scene.add(Displays.item(FlightSight.stack("airscrew"), Xf.at(0, 1.1, 0).scale(0.001f)));
		scene.every(2, () -> scene.tween(blade, Xf.at(0, 1.1, 0).rotX(90).rotZ(scene.age() * 34f % 360).scale(3.2f), scene.age() < 3 ? 1 : 2));
		scene.lifetime(30).start();
		for (int i = 0; i < 30; i++) {
			int age = i;
			Tasks.later(1 + i, () -> {
				if (!player.isAlive() || player.level() != level) {
					return;
				}
				if (age % 2 == 0) {
					Vec3 is = player.getKnownMovement();
					player.connection.send(new ClientboundSetEntityMotionPacket(player.getId(), new Vec3(is.x, age < 22 ? 0.2 : 0.02, is.z)));
					player.resetFallDistance();
				}
				if (age % 6 == 3) {
					for (LivingEntity each : Gear.nearby(level, player.position().add(0, 0.5, 0), 5, Gear.enemies(player))) {
						act.strike(player, each, 78);
					}
					Acts.sound(player, "entity.player.attack.sweep", 1.2, 0.6 + age * 0.02);
					Sfx.circle(level, player.position().add(0, 0.3, 0), 4.2, new DustParticleOptions(SAND, 1.4f), 20);
				}
			});
		}
		Acts.sound(player, "block.grindstone.use", 0.8, 0.5);
		Tasks.later(32, () -> Acts.effect(player, MobEffects.SLOW_FALLING, 2.5, 0));
	}

	private static Xf rope(Vec3 from, Vec3 to, float thick) {
		Vec3 way = to.subtract(from);
		return Xf.at(from.add(way.scale(0.5))).aim(way.x, way.y, way.z).scale(thick, thick, (float) Math.max(0.01, way.length())).centered();
	}

	private static void peg(ServerPlayer player, Acts act) {
		ServerLevel level = player.level();
		Vec3 at = Acts.aim(player, 18);
		act.blast(player, at, SPRUCE, 5, 9, 190, hits -> {
			Acts.sound(level, at, "block.wood.place", 2, 0.5);
			Acts.sound(level, at, "item.lead.tied", 1.6, 0.6);
			level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blk.of("cc:flight_sand")), at.x, at.y + 0.2, at.z, 40, 1, 0.2, 1, 0.1);
			List<LivingEntity> held = hits.stream().filter(each -> !Gear.resistsControl(each)).limit(8).toList();
			Scene scene = Scene.at(level, at).budget(SceneVfx.Kind.COSMETIC, 1 + held.size());
			var stake = scene.add(Displays.block(Blk.of("stripped_oak_log"), Xf.at(0, 0.35, 0).scale(0.3f, 1.1f, 0.3f).rotX(14).centered()));
			var lines = held.stream().map(each -> scene.add(Displays.block(Blk.of("hay_block"), rope(new Vec3(0, 0.7, 0), new Vec3(0, 0.71, 0.1), 0.06f)))).toList();
			scene.every(2, () -> {
				for (int i = 0; i < held.size(); i++) {
					LivingEntity each = held.get(i);
					Vec3 off = each.position().subtract(at), flat = off.multiply(1, 0, 1);
					if (!each.isAlive()) {
						scene.tween(lines.get(i), rope(new Vec3(0, 0.7, 0), new Vec3(0, 0.71, 0.1), 0.001f), 2);
						continue;
					}
					if (flat.length() > 2.6) {
						Vec3 in = flat.normalize().scale(-0.24 - 0.05 * flat.length());
						each.setDeltaMovement(in.x, Math.min(0.05, each.getDeltaMovement().y), in.z);
						each.needsSync = true;
					}
					scene.tween(lines.get(i), rope(new Vec3(0, 0.7, 0), off.add(0, each.getBbHeight() * 0.5, 0), 0.06f), 2);
				}
			});
			scene.at(78, () -> {
				held.stream().filter(LivingEntity::isAlive).forEach(each -> {
					act.strike(player, each, 190);
					each.setDeltaMovement(at.subtract(each.position()).multiply(0.25, 0, 0.25).add(0, 0.35, 0));
					each.needsSync = true;
				});
				Acts.sound(level, at, "entity.fishing_bobber.retrieve", 1.6, 0.5);
			});
			scene.lifetime(84).start();
			hits.stream().filter(Gear::resistsControl).forEach(each -> Tasks.later(78, () -> {
				if (each.isAlive()) {
					act.strike(player, each, 190);
				}
			}));
		});
	}

	private static void seven(ServerPlayer player, Acts act) {
		ServerLevel level = player.level();
		Vec3 look = player.getLookAngle().multiply(1, 0, 1), ahead = look.lengthSqr() < 1.0E-4 ? new Vec3(0, 0, 1) : look.normalize(), side = new Vec3(-ahead.z, 0, ahead.x), from = player.position();
		Scene scene = Scene.at(level, from).budget(SceneVfx.Kind.COSMETIC, 7);
		Acts.sound(player, "entity.breeze.inhale", 1, 1.4);
		for (int i = 0; i < 7; i++) {
			double k = i - 3;
			Vec3 waits = side.scale(k * 0.95).add(0, 2.5 - 0.09 * k * k, 0).add(ahead.scale(0.3 - 0.05 * k * k));
			var shaft = scene.add(Displays.item(FlightSight.stack("shaft"), Xf.at(waits.add(0, -1, 0)).aim(ahead.x, 0.02, ahead.z).scale(0.001f)));
			int goes = 16 + i * 2, which = i;
			scene.at(1 + i, () -> scene.tween(shaft, Xf.at(waits).aim(ahead.x, 0.02, ahead.z).scale(0.9f), 5));
			scene.at(goes, () -> {
				List<LivingEntity> near = Gear.nearby(level, player.position(), 30, Gear.enemies(player)).stream().filter(player::hasLineOfSight).sorted(java.util.Comparator.comparingDouble(each -> each.distanceToSqr(player))).toList();
				Vec3 end = near.isEmpty() ? waits.add(ahead.scale(26)) : near.get(which % near.size()).getEyePosition().subtract(from).add(0, -0.4, 0), way = end.subtract(waits);
				scene.tween(shaft, Xf.at(end).aim(way.x, way.y, way.z).scale(0.9f), 4);
				Acts.sound(level, from.add(waits), "entity.arrow.shoot", 0.8, 1.3);
				if (!near.isEmpty()) {
					LivingEntity hit = near.get(which % near.size());
					Tasks.later(4, () -> {
						if (hit.isAlive() && player.isAlive()) {
							act.strike(player, hit, 130);
						}
					});
				}
			});
			scene.at(goes + 7, () -> scene.tween(shaft, Xf.at(waits).scale(0.001f), 2));
		}
		scene.lifetime(44).start();
	}

	private static void whirl(ServerPlayer player, Acts act) {
		ServerLevel level = player.level();
		Vec3 at = Acts.aim(player, 24);
		Scene scene = Scene.at(level, at).budget(SceneVfx.Kind.COSMETIC, 6);
		for (int k = 0; k < 6; k++) {
			int row = k;
			var turn = scene.add(Displays.item(FlightSight.stack("whorl", k % 2 == 0 ? PALE : SAND), Xf.at(0, 0.3 + k * 0.8, 0).scale(0.001f)));
			scene.every(3, () -> {
				float wide = (float) ((1.1 + row * 0.42) * Math.min(1, scene.age() / 8.0) * (scene.age() > 58 ? 0.01 : 1));
				scene.tween(turn, Xf.at(0, 0.3 + row * 0.8, 0).rotY((scene.age() * (18 + row * 2) + row * 60) % 360).scale(Math.max(0.001f, wide), 1, Math.max(0.001f, wide)), 3);
			});
		}
		scene.every(2, () -> {
			for (LivingEntity each : Gear.nearby(level, at, 6, Gear.enemies(player))) {
				Vec3 in = at.subtract(each.position()).multiply(1, 0, 1);
				boolean beat = scene.age() % 10 == 0 && scene.age() > 4 && scene.age() < 60;
				if (beat) {
					act.strike(player, each, 85);
				}
				if (!Gear.resistsControl(each) && scene.age() < 58) {
					double up = at.y + 2.4 - each.getY();
					each.setDeltaMovement(in.x * 0.16 - in.z * 0.11, Math.clamp(up * 0.16, -0.2, 0.3), in.z * 0.16 + in.x * 0.11);
					each.needsSync = true;
					each.resetFallDistance();
				}
			}
			if (scene.age() % 6 == 0) {
				Sfx.helix(level, at, 2.4, 4.4, 1.2, new DustParticleOptions(SAND, 1.3f), 18);
			}
		});
		scene.at(60, () -> {
			for (LivingEntity each : Gear.nearby(level, at, 6, Gear.enemies(player))) {
				act.strike(player, each, 260);
				if (!Gear.resistsControl(each)) {
					each.setDeltaMovement(0, -0.9, 0);
					each.needsSync = true;
				}
			}
			Acts.sound(level, at, "entity.breeze.wind_burst", 1.6, 0.7);
			Sfx.circle(level, at.add(0, 0.2, 0), 4, ParticleTypes.CLOUD, 30);
		});
		scene.lifetime(66).start();
		Acts.sound(level, at, "entity.breeze.whirl", 1.6, 0.8);
	}

	/** Whether somebody is having their twelve seconds. */
	static boolean twelve(ServerPlayer player) {
		return TWELVE.getOrDefault(player.getUUID(), 0L) > player.level().getGameTime();
	}

	private static void fly(ServerPlayer player) {
		TWELVE.put(player.getUUID(), player.level().getGameTime() + 242);
		boolean[] off = {false};
		for (int i = 0; i < 240; i++) {
			int age = i;
			Tasks.later(1 + i, () -> {
				if (off[0]) {
					return;
				}
				off[0] = !player.isAlive() || player.hasDisconnected() || player.isShiftKeyDown() && age > 5 || age == 239;
				if (off[0]) {
					TWELVE.remove(player.getUUID());
					Acts.effect(player, MobEffects.SLOW_FALLING, 7, 0);
					Acts.sound(player, "block.copper_bulb.turn_off", 1.2, 1.6);
					Txt.actionBar(player, age == 239 ? "&fTwelve. &7That was that." : "&7You stopped it at " + age / 20 + ".");
					return;
				}
				if (age % 2 == 0) {
					double speed = Math.min(0.72, 0.2 + age * 0.03);
					player.connection.send(new ClientboundSetEntityMotionPacket(player.getId(), player.getLookAngle().scale(speed)));
				}
				player.resetFallDistance();
				player.connection.resetFlyingTicks();
				if (age % 20 == 0) {
					Txt.actionBar(player, "&f" + (age / 20 + 1));
					Acts.sound(player, "block.note_block.hat", 0.9, age >= 200 ? 1.5 : 1.1);
				}
				if (age % 4 == 0) {
					Vec3 at = player.position().add(0, 0.8, 0);
					Viewers.particle(player.level(), at, new DustParticleOptions(PALE, 1.0f), 3, 0.4, 0.3, 0.4, 0);
				}
			});
		}
		Acts.sound(player, "block.copper_bulb.turn_on", 1.2, 1.4);
		Acts.sound(player, "entity.breeze.jump", 1, 0.8);
	}

	// what lives here

	private void creatures(Kit kit) {
		moult = kit.creature(MobType.define("flight_moult", EntityTypes.ALLAY).name("Moult").hp(18).every(90, mob -> {
			// Feathers in the shape of a bird that is not in them. They settle on a place and everything that stands there goes up.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) < 260) {
				ServerLevel level = (ServerLevel) mob.level();
				Vec3 at = player.position();
				Telegraph.circle(level, at, 2.4, 24, PALE).onFire(() -> {
					if (!mob.isAlive()) {
						return;
					}
					for (int i = 0; i < 8; i++) {
						double a = i * Math.PI / 4;
						Vec3 foot = at.add(Math.cos(a) * 1.8, 0.1, Math.sin(a) * 1.8);
						level.sendParticles(new TrailParticleOption(foot.add(-0.8 * Math.sin(a), 5, 0.8 * Math.cos(a)), PALE, 14), foot.x, foot.y, foot.z, 2, 0.15, 0.1, 0.15, 0);
					}
					Acts.sound(level, at, "entity.breeze.wind_burst", 1.1, 1.3);
					if (player.isAlive() && player.level() == level && player.position().subtract(at).horizontalDistance() < 2.6 && Math.abs(player.getY() - at.y) < 3) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.05).knockback(0));
						OneGust.toss(player, new Vec3(0, 0.78, 0));
					}
				});
				Acts.sound(mob, "entity.parrot.fly", 1.4, 0.7);
			}
		}).hunts(), Look.shell("flight_moult"));
		tryer = kit.creature(MobType.define("flight_tryer", EntityTypes.HUSK).name("Tryer").hp(28).speed(1.05).every(80, mob -> {
			// Somebody with a wing strapped to each arm. It runs at you, takes off, gets four blocks and comes down on its face.
			if (mob.getTarget() instanceof ServerPlayer player && mob.onGround() && player.distanceToSqr(mob) > 12 && player.distanceToSqr(mob) < 260) {
				ServerLevel level = (ServerLevel) mob.level();
				Vec3 from = mob.position(), way = player.position().subtract(from).multiply(1, 0, 1).normalize(), to = from.add(way.scale(12));
				Telegraph.line(level, from, to, 2.2, 22, SPRUCE).onFire(() -> {
					if (!mob.isAlive()) {
						return;
					}
					mob.setDeltaMovement(way.scale(1.25).add(0, 0.34, 0));
					mob.needsSync = true;
					Acts.sound(mob, "entity.phantom.flap", 1.6, 0.8);
					for (int i = 1; i <= 9; i++) {
						Tasks.later(i, () -> {
							if (mob.isAlive() && player.isAlive() && player.level() == level && mob.distanceToSqr(player) < 4.4 && Acts.every(player, "flight_tryer", 14)) {
								Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.07).knockback(0.8));
							}
						});
					}
					Tasks.later(16, () -> {
						if (mob.isAlive()) {
							Acts.sound(mob, "block.wood.break", 1.4, 0.8);
							level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blk.of("cc:flight_vane")), mob.getX(), mob.getY() + 0.4, mob.getZ(), 14, 0.5, 0.2, 0.5, 0.05);
							Acts.effect(mob, MobEffects.SLOWNESS, 1.4, 5);
						}
					});
				});
				Acts.sound(mob, "item.armor.equip_elytra", 1.3, 0.7);
			}
		}), Look.suit("flight_tryer").withHead().withShell("flight_tryer").raised(1.1));
		ballast = kit.creature(MobType.define("flight_ballast", EntityTypes.ZOMBIE).name("Ballast").hp(42).speed(0.62).every(100, mob -> {
			// Bags of sand on two legs. It is the one thing here that comes down as it should, and it does that on you.
			if (mob.getTarget() instanceof ServerPlayer player && mob.onGround() && player.distanceToSqr(mob) < 130) {
				ServerLevel level = (ServerLevel) mob.level();
				Vec3 at = player.position(), way = at.subtract(mob.position());
				Telegraph.circle(level, at, 3.2, 30, 0x8A7048);
				Tasks.later(4, () -> {
					if (mob.isAlive()) {
						mob.setDeltaMovement(way.x * 0.052, 0.95, way.z * 0.052);
						mob.needsSync = true;
						Acts.sound(mob, "entity.goat.long_jump", 1.4, 0.5);
					}
				});
				Tasks.later(24, () -> {
					if (mob.isAlive()) {
						mob.teleportTo(at.x, Math.min(mob.getY(), at.y + 9), at.z);
						mob.setDeltaMovement(0, -1.6, 0);
						mob.needsSync = true;
					}
				});
				Tasks.later(30, () -> {
					if (!mob.isAlive()) {
						return;
					}
					Acts.sound(level, at, "block.sand.fall", 2, 0.5);
					Acts.sound(level, at, "entity.generic.explode", 0.7, 1.4);
					level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blk.of("cc:flight_sand")), at.x, at.y + 0.2, at.z, 50, 1.6, 0.1, 1.6, 0.12);
					if (player.isAlive() && player.level() == level && player.position().subtract(at).horizontalDistance() < 3.3 && Math.abs(player.getY() - at.y) < 2.5) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.09).knockback(0.6));
					}
				});
			}
		}), Look.suit("flight_ballast").withHead());
		MobType keeper = kit.creature(MobType.define("flight_timekeeper", EntityTypes.VINDICATOR).name("The Timekeeper").hp(52).speed(1.0).scale(1.28).every(76, mob -> {
			// He starts his watch where you stand and stops it where you are. Both count.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) < 320) {
				ServerLevel level = (ServerLevel) mob.level();
				Acts.sound(mob, "block.copper_bulb.turn_on", 1.6, 1.5);
				mark(mob, player, level, player.position(), 30, 0.10);
				for (int i = 1; i <= 2; i++) {
					Tasks.later(i * 6, () -> Acts.sound(mob, "block.note_block.hat", 1.2, 1.2));
				}
				Tasks.later(18, () -> {
					if (mob.isAlive() && player.isAlive() && player.level() == level) {
						Acts.sound(mob, "block.copper_bulb.turn_off", 1.6, 1.5);
						mark(mob, player, level, player.position(), 22, 0.10);
					}
				});
			}
		}), Look.suit("flight_timekeeper").withHead());
		local(moult, 4);
		local(tryer, 6);
		local(ballast, 4);
		hunter(keeper);
		body = kit.creature(CopyBoss.body("flight_headwind", "The Headwind", EntityTypes.ZOMBIE, 3.3).speed(0.0), null);
	}

	/** A dial on the ground with a hand that goes round once. When it is round, whoever is on it is out of time. */
	private static void mark(Mob mob, ServerPlayer player, ServerLevel level, Vec3 at, int ticks, double share) {
		Scene dial = Scene.at(level, at).budget(SceneVfx.Kind.COSMETIC, 1);
		var hand = dial.add(Displays.skyLit(Displays.block(Blk.of("black_concrete"), Xf.at(0, 0.09, 0).scale(0.001f))));
		for (int i = 0; i <= ticks / 5; i++) {
			int step = i;
			dial.at(1 + i * 5, () -> {
				double a = Math.PI * 2 * (step + 1) / (ticks / 5.0 + 1);
				dial.tween(hand, rope(new Vec3(0, 0.09, 0), new Vec3(Math.sin(a) * 2.1, 0.09, -Math.cos(a) * 2.1), 0.1f), 5);
			});
		}
		dial.lifetime(ticks + 2).start();
		Telegraph.circle(level, at, 2.5, ticks, 0xE8E2D0).onFire(() -> {
			if (!mob.isAlive()) {
				return;
			}
			Acts.sound(level, at, "block.bell.use", 1.3, 1.6);
			Sfx.circle(level, at.add(0, 0.2, 0), 2.3, new DustParticleOptions(0x2A2A2E, 1.6f), 26);
			if (player.isAlive() && player.level() == level && player.position().subtract(at).horizontalDistance() < 2.6 && Math.abs(player.getY() - at.y) < 3) {
				Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * share).knockback(0));
				Acts.effect(player, MobEffects.SLOWNESS, 1.6, 2);
			}
		});
	}

	private void sites(Kit kit) {
		// None of them is left to chance: stands() puts each where the wind would have.
		site("flight_boat_house", "The Boat House", 0, "flight_ballast", "flight_tryer", "flight_tryer");
		site("flight_lifted_ship", "The Ship That Was Picked Up", 0, "flight_ballast", "flight_ballast", "flight_moult");
		site("flight_kite_winch", "The Winch", 0, "flight_moult", "flight_moult", "flight_tryer");
		site("flight_first_tries", "The First Try", 0, "flight_tryer", "flight_tryer", "flight_tryer");
		site("flight_shed", "The Umbrella", 0);
		kit.loot("flight_boat_house", Loot.drop("flight_station_biscuit", 1, 4, 0.8), Loot.drop("minecraft:string", 3, 10, 0.7), Loot.drop("minecraft:lantern", 1, 3, 0.4), Loot.rare("flight_ground_peg", 0.02));
		kit.loot("flight_lifted_ship", Loot.drop("minecraft:gold_ingot", 2, 8, 0.6), Loot.drop("flight_station_biscuit", 1, 3, 0.6), Loot.drop("minecraft:cod", 2, 7, 0.5), Loot.rare("flight_trim_tab", 0.02));
		kit.loot("flight_kite_winch", Loot.drop("minecraft:string", 6, 18, 0.9), Loot.drop("minecraft:feather", 3, 12, 0.8), Loot.drop("flight_dropped_egg", 1, 3, 0.5), Loot.rare("flight_trim_tab", 0.03));
		kit.loot("flight_first_tries", Loot.drop("minecraft:feather", 4, 14, 0.8), Loot.drop("minecraft:paper", 2, 8, 0.6), Loot.drop("flight_dropped_egg", 1, 3, 0.6), Loot.rare("flight_ground_peg", 0.02));
		kit.loot("flight_shed", Loot.drop("flight_dropped_egg", 1, 4, 0.8), Loot.drop("flight_station_biscuit", 1, 4, 0.7), Loot.drop("minecraft:coal", 3, 9, 0.6), Loot.drop("flight_stopwatch", 1, 1, 0.12));
		kit.loot("flight_windbreak", Loot.drop("minecraft:gold_ingot", 4, 12, 0.7), Loot.drop("flight_dropped_egg", 2, 4, 0.8), Loot.drop("minecraft:feather", 6, 16, 0.8));
		kit.loot("flight_subject", Loot.drop("flight_stopwatch", 1, 1, 0.5), Loot.drop("minecraft:gold_ingot", 3, 9, 0.8), Loot.drop("flight_dropped_egg", 1, 3, 0.8), Loot.drop("minecraft:feather", 1, 1, 1));
		kit.loot("flight_engine", Loot.drop("minecraft:iron_ingot", 4, 14, 0.8), Loot.drop("minecraft:copper_ingot", 4, 12, 0.7), Loot.drop("minecraft:coal", 4, 12, 0.6));
		kit.loot("flight_hub", Loot.drop("raw_flight_liftcopper", 3, 8, 0.8), Loot.drop("raw_flight_quillstone", 3, 9, 0.8), Loot.drop("flight_dropped_egg", 1, 3, 0.7), Loot.rare("flight_trim_tab", 0.05));
		kit.loot("flight_tip", Loot.drop("raw_flight_spar_gold", 2, 6, 0.8), Loot.drop("raw_flight_liftcopper", 3, 9, 0.8), Loot.drop("minecraft:gold_ingot", 4, 12, 0.7), Loot.drop("flight_held_breath", 1, 1, 0.2), Loot.rare("flight_ground_peg", 0.06), Loot.rare("flight_trim_tab", 0.06));
		kit.loot("flight_landing", Loot.drop("minecraft:cake", 1, 1, 0.7), Loot.drop("flight_dropped_egg", 1, 4, 0.8), Loot.drop("minecraft:gold_ingot", 2, 8, 0.6));
		kit.loot("flight_tower", Loot.drop("minecraft:iron_ingot", 5, 16, 0.8), Loot.drop("minecraft:string", 4, 12, 0.7), Loot.drop("raw_flight_spar_gold", 1, 4, 0.5), Loot.rare("flight_ground_peg", 0.04));
	}

	@Override
	public @Nullable CopyBoss boss(ServerLevel level, Vec3 centre, int participants) {
		return new Headwind(this, body, moult, level, centre, participants);
	}
}
