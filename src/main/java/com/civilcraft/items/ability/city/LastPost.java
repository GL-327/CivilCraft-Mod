package com.civilcraft.items.ability.city;

import com.civilcraft.CivilCraft;
import com.civilcraft.core.Tasks;
import com.civilcraft.core.gui.PlayerPicker;
import com.civilcraft.core.text.Txt;
import com.civilcraft.items.Abilities;
import com.civilcraft.items.AbilityContext;
import com.civilcraft.items.AbilityUse;
import com.civilcraft.items.CustomItems;
import com.civilcraft.items.Trigger;
import com.civilcraft.items.ability.Act;
import com.civilcraft.social.Deal;
import com.civilcraft.vfx.Fx;
import com.civilcraft.vfx.Sfx;
import java.util.List;
import java.util.UUID;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * The Last Post: a paper bird takes what is in the other hand to somebody else, wherever they are.
 *
 * <p>The stack is out of the sender's pack for the two seconds the bird flies and nowhere but in {@link #parcel}. Whatever ends the flight
 * early, a player who leaves or dies, a world save or the server stopping, hands it over on the spot. No save ever holds it in the air, so
 * after a crash it is where both players were last saved with it.
 */
final class LastPost extends Act {
	private static final int PAPER = 0xF7EFD8;
	private static final int LEAVES = 22;
	private static final int COMES = 24;

	private final UUID to;
	private final String name;
	private final Component what;
	private final Parcel<ItemStack> parcel;
	private final ItemStack shown;
	private @Nullable PaperBird bird;
	private boolean gone;

	private LastPost(ServerPlayer owner, ServerPlayer to, ItemStack stack) {
		super(owner);
		this.to = to.getUUID();
		name = to.getPlainTextName();
		what = named(stack);
		shown = stack.copyWithCount(1);
		parcel = new Parcel<>(stack);
	}

	static void init() {
		ServerLifecycleEvents.BEFORE_SAVE.register((server, flush, force) -> {
			List<LastPost> flying = Act.all(LastPost.class);
			if (!flying.isEmpty()) {
				// The game has just written the players down, without what is in the air. It is handed over now and they are written down again.
				flying.forEach(act -> act.finish(true));
				server.getPlayerList().saveAll();
			}
		});
	}

	/** A click asks who it is for. The answer comes back as a use on that player and is what costs time. */
	static boolean post(AbilityUse use) {
		ServerPlayer player = use.player();
		ItemStack stack = player.getOffhandItem();
		String why = refusal(player, stack);
		if (why != null) {
			return City.refuse(player, why);
		}
		if (use.context().target() instanceof ServerPlayer to) {
			return send(player, to, stack);
		}
		List<ServerPlayer> others = Tasks.server().getPlayerList().getPlayers().stream().filter(other -> other != player && !other.isSpectator()).toList();
		if (others.isEmpty()) {
			return City.refuse(player, "There is nobody else to write to.");
		}
		ItemStack seen = stack.copy();
		String text = "&7Sends them &f" + stack.getCount() + "x " + stack.getHoverName().getString() + "&7.";
		PlayerPicker.choose(player, "&8Who is it for?", others, other -> List.of(text, "", "&eClick to send"), other -> {
			player.closeContainer();
			if (!ItemStack.matches(seen, player.getOffhandItem())) {
				City.refuse(player, "That is no longer in your other hand.");
			} else if (!City.POST.equals(CustomItems.idOf(player.getMainHandItem()))) {
				City.refuse(player, "The bird is no longer in your hand.");
			} else {
				Abilities.fire(player, Trigger.RIGHT_CLICK, AbilityContext.entity(other, 0));
			}
		}, null);
		return false;
	}

	private static @Nullable String refusal(ServerPlayer player, ItemStack stack) {
		if (Act.of(player, LastPost.class) != null) {
			return "The bird is not back yet.";
		}
		if (stack.isEmpty()) {
			return "Hold what you want to send in your other hand.";
		}
		if (City.isOut(stack)) {
			return "Wait until it is back in your hand.";
		}
		return City.KEY.equals(CustomItems.idOf(stack)) ? "That key was cut for one person." : null;
	}

	private static boolean send(ServerPlayer player, ServerPlayer to, ItemStack stack) {
		if (to == player || to.hasDisconnected() || !to.isAlive() || to.isSpectator()) {
			return City.refuse(player, "The bird does not find " + to.getPlainTextName() + ".");
		}
		player.stopUsingItem();
		player.setItemInHand(InteractionHand.OFF_HAND, ItemStack.EMPTY);
		LastPost act = new LastPost(player, to, stack);
		act.begin();
		City.tell(player, "&fThe bird is on its way to &e" + act.name);
		Sfx.play(player.level(), player.getEyePosition(), SoundEvents.BOOK_PAGE_TURN.value(), 1f, 1.4f);
		return true;
	}

	private static Component named(ItemStack stack) {
		return Component.empty().append(Txt.of("&f" + stack.getCount() + "x ")).append(stack.getHoverName());
	}

	/** Whom it is for, while they can take it. */
	private @Nullable ServerPlayer friend() {
		ServerPlayer there = gone ? null : Tasks.server().getPlayerList().getPlayer(to);
		return there != null && there.isAlive() && !there.isSpectator() && !there.hasDisconnected() ? there : null;
	}

	@Override
	protected boolean step(int age) {
		ServerPlayer friend = friend();
		if (friend == null) {
			return false;
		}
		if (age == 0) {
			bird = new PaperBird(owner, shown, true, LEAVES);
		} else if (age == LEAVES) {
			bird.fold();
			bird = new PaperBird(friend, shown, false, COMES);
			Sfx.play(friend.level(), friend.getEyePosition(), SoundEvents.BOOK_PAGE_TURN.value(), 0.8f, 1.2f);
		}
		bird.fly(age < LEAVES ? age : age - LEAVES);
		return age < LEAVES + COMES;
	}

	@Override
	protected void left(ServerPlayer player) {
		if (player.getUUID().equals(to)) {
			gone = true;
			finish(false);
		}
	}

	@Override
	protected void end(boolean cut) {
		if (bird != null) {
			bird.fold();
		}
		ServerPlayer friend = friend();
		int took = parcel.handOver(
			stack -> friend != null && packs(friend, stack),
			stack -> owner.isAlive() && takesBack(stack),
			stack -> lay(friend != null && (owner.hasDisconnected() || !owner.isAlive()) ? friend : owner, stack),
			stack -> lay(friend != null ? friend : owner, stack));
		switch (took) {
			case 0 -> arrived(friend);
			case 1 -> say(owner, line("&f" + name, friend == null ? " &7is gone. The bird brought back " : "&7's pack is full. The bird brought back ", what, "&7."));
			case 2, 3 -> {
				Component line = line("&7The bird found no room for ", "", what, "&7. It lies on the ground.");
				say(owner, line);
				if (friend != null) {
					say(friend, line);
				}
			}
			default -> CivilCraft.LOGGER.error("The post of {} for {} could not be handed over: {}", owner.getPlainTextName(), name, what.getString());
		}
	}

	private void arrived(ServerPlayer friend) {
		CivilCraft.LOGGER.info("{} posted {} to {}", owner.getPlainTextName(), what.getString(), name);
		say(friend, line("&f" + owner.getPlainTextName(), " &7sent you ", what, "&7."));
		say(owner, line("&f" + name, " &7has your ", what, "&7."));
		Vec3 chest = friend.position().add(0, 1.2, 0);
		Sfx.play(friend.level(), chest, SoundEvents.ALLAY_ITEM_GIVEN, 0.9f, 1.1f);
		Sfx.play(friend.level(), chest, SoundEvents.ITEM_PICKUP, 0.6f, 1.2f);
		Fx.burst(friend.level(), chest, 1.3, PAPER, 8, 16, "mote");
		Sfx.playTo(owner, SoundEvents.EXPERIENCE_ORB_PICKUP, 0.4f, 1.6f);
	}

	private static Component line(String who, String text, Component what, String end) {
		return Component.empty().append(Txt.PREFIX).append(Txt.of(who + text)).append(what).append(Txt.of(end));
	}

	private static void say(ServerPlayer player, Component line) {
		if (!player.hasDisconnected()) {
			player.sendSystemMessage(line);
		}
	}

	/** All of it into their pack or nothing. */
	private static boolean packs(ServerPlayer player, ItemStack stack) {
		Inventory pack = player.getInventory();
		if (!Deal.fits(List.of(stack), pack, 0, Inventory.INVENTORY_SIZE)) {
			return false;
		}
		pack.add(stack);
		return true;
	}

	private boolean takesBack(ItemStack stack) {
		if (owner.getOffhandItem().isEmpty()) {
			owner.setItemInHand(InteractionHand.OFF_HAND, stack);
			return true;
		}
		return packs(owner, stack);
	}

	/** Down at somebody's feet, where it stays until it is picked up. */
	private static boolean lay(ServerPlayer at, ItemStack stack) {
		ItemEntity lying = new ItemEntity(at.level(), at.getX(), at.getY() + 0.4, at.getZ(), stack, 0, 0.1, 0);
		lying.setUnlimitedLifetime();
		lying.setDefaultPickUpDelay();
		return at.level().addFreshEntity(lying);
	}
}
