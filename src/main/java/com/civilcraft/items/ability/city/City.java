package com.civilcraft.items.ability.city;

import com.civilcraft.core.hud.ActionBar;
import com.civilcraft.core.text.Txt;
import com.civilcraft.items.AbilityUse;
import com.civilcraft.items.ability.Act;
import com.civilcraft.items.ability.Clicks;
import com.civilcraft.items.ability.slayer.Gear;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Scene;
import com.civilcraft.vfx.SceneVfx;
import com.civilcraft.vfx.Xf;
import eu.pb4.polymer.virtualentity.api.elements.TextDisplayElement;
import java.util.Set;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.entity.Display;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.boss.enderdragon.EnderDragon;
import net.minecraft.world.entity.boss.wither.WitherBoss;
import net.minecraft.world.entity.monster.warden.Warden;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.Vec3;

/** What the goods of the city have in common: their ids, the pieces they are drawn with and one place that starts them all. */
public final class City {
	public static final String WHISTLE = "handcar_whistle";
	public static final String BOOK = "overdue_book";
	public static final String SKY = "pocket_sky";
	public static final String GAVEL = "going_going_gone";
	public static final String COIN = "small_change";
	public static final String POST = "last_post";
	public static final String BELL = "closing_bell";
	public static final String COG = "spare_minute";
	public static final String MARROW = "old_marrows_bell";
	public static final String FLAG = "second_wind";
	public static final String PASS = "visitors_pass";
	public static final String CHALK = "door_chalk";
	public static final String TUNA = "the_one_that_got_away";
	public static final String LINE = "party_line";
	public static final String PAN = "warming_pan";
	public static final String KEY = "key_to_the_city";

	static final Set<String> ALL = Set.of(WHISTLE, BOOK, SKY, GAVEL, COIN, POST, BELL, COG, MARROW, FLAG, PASS, CHALK, TUNA, LINE, PAN, KEY);

	private static boolean ready;

	private City() {
	}

	public static void init() {
		if (ready) {
			return;
		}
		ready = true;
		Act.listen();
		Seat.init();
		Swings.init();
		Bidding.init();
		Slap.init();
		Clicks.once(ALL.toArray(String[]::new));
		Clicks.first(FLAG, SecondWind::click);
		Clicks.over(COG, SpareMinute::opens);
		VisitorsPass.init();
		ClosingBell.init();
		WarmingPan.init();
		LastPost.init();
		KeyOwner.init();
	}

	public static boolean draw(AbilityUse use) {
		return DoorChalk.draw(use);
	}

	/** A sound by its name in the game's own files, for the ones a block makes and the game no longer lists by hand. */
	public static SoundEvent sound(String name) {
		return SoundEvent.createVariableRangeEvent(Identifier.withDefaultNamespace(name));
	}

	public static boolean ringForMarrow(AbilityUse use) {
		return OldMarrow.ring(use);
	}

	public static boolean openSky(AbilityUse use) {
		return PocketSky.open(use);
	}

	public static boolean plantFlag(AbilityUse use) {
		return SecondWind.plant(use);
	}

	public static boolean windForward(AbilityUse use) {
		return SpareMinute.wind(use);
	}

	public static boolean tossLock(AbilityUse use) {
		return VisitorsPass.toss(use);
	}

	public static boolean flickCoin(AbilityUse use) {
		return SmallChange.flick(use);
	}

	public static boolean throwBook(AbilityUse use) {
		return OverdueBook.open(use);
	}

	public static boolean ringClosing(AbilityUse use) {
		return ClosingBell.ring(use);
	}

	public static boolean makeBreakfast(AbilityUse use) {
		return WarmingPan.sit(use);
	}

	public static boolean post(AbilityUse use) {
		return LastPost.post(use);
	}

	public static boolean putUpLight(AbilityUse use) {
		return PartyLine.ring(use);
	}

	public static boolean turnKey(AbilityUse use) {
		return CityKey.turn(use);
	}

	/** Whether a stack is in the air or over a fire right now and must not be drawn in the hand as well. */
	public static boolean isOut(ItemStack stack) {
		return Away.isOut(stack);
	}

	/** Those that shrug off most of what holds others: our own bosses and the great ones of the game. */
	public static boolean isBoss(LivingEntity entity) {
		return Gear.resistsControl(entity) || entity instanceof EnderDragon || entity instanceof WitherBoss || entity instanceof Warden;
	}

	public static boolean blowWhistle(AbilityUse use) {
		return Handcar.blow(use);
	}

	/** Words that pop up in the air, hang there and are gone. Everybody can read them, on Bedrock as well. */
	public static void shout(ServerLevel level, Vec3 at, String text, float size, int ticks) {
		TextDisplayElement words = Displays.billboard(Displays.fullBright(Displays.text(Txt.of(text), Xf.identity().scale(0.1f))), Display.BillboardConstraints.CENTER);
		words.setBackground(0);
		words.setShadow(true);
		Scene scene = Scene.at(level, at).budget(SceneVfx.Kind.COSMETIC, 1);
		scene.add(Displays.viewRange(words, 0.7f));
		scene.at(1, () -> scene.tween(words, Xf.identity().scale(size * 1.2f), 3));
		scene.at(4, () -> scene.tween(words, Xf.identity().scale(size), 2));
		scene.at(ticks - 6, () -> scene.tween(words, Xf.at(0, 0.5, 0).scale(0.02f), 6));
		scene.lifetime(ticks).start();
	}

	/** A line over the hotbar for two seconds. */
	public static void tell(ServerPlayer player, String text) {
		ActionBar.flash(player, Txt.of(text), 40);
	}

	/** Says why nothing happens. Always false, so that a use can end with it: it costs neither mana nor time. */
	public static boolean refuse(ServerPlayer player, String why) {
		tell(player, "&c" + why);
		return false;
	}
}
