package com.elementalblades.item;

import com.elementalblades.material.ModItemTier;
import com.elementalblades.registry.ModItemGroup;
import net.minecraft.client.util.ITooltipFlag;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.item.Rarity;
import net.minecraft.item.SwordItem;
import net.minecraft.util.ActionResult;
import net.minecraft.util.Hand;
import net.minecraft.util.text.ITextComponent;
import net.minecraft.util.text.TextFormatting;
import net.minecraft.util.text.TranslationTextComponent;
import net.minecraft.world.World;
import net.minecraft.world.server.ServerWorld;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.api.distmarker.OnlyIn;

import javax.annotation.Nullable;
import java.util.List;

public abstract class KatanaItem extends SwordItem {

    protected KatanaItem(int damageModifier, float speedModifier) {
        super(ModItemTier.ELEMENTAL, damageModifier, speedModifier,
                new Item.Properties().tab(ModItemGroup.TAB).rarity(Rarity.EPIC).fireResistant());
    }

    protected abstract void castAbility(ServerWorld world, PlayerEntity player);

    protected abstract void spawnHitEffect(ServerWorld world, LivingEntity target);

    @Override
    public ActionResult<ItemStack> use(World world, PlayerEntity player, Hand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (player.getCooldowns().isOnCooldown(this)) {
            return ActionResult.fail(stack);
        }
        player.getCooldowns().addCooldown(this, 60);
        if (world instanceof ServerWorld) {
            castAbility((ServerWorld) world, player);
            stack.hurtAndBreak(2, player, p -> p.broadcastBreakEvent(hand));
        }
        return ActionResult.sidedSuccess(stack, world.isClientSide());
    }

    @Override
    public boolean hurtEnemy(ItemStack stack, LivingEntity target, LivingEntity attacker) {
        if (target.level instanceof ServerWorld) {
            spawnHitEffect((ServerWorld) target.level, target);
        }
        return super.hurtEnemy(stack, target, attacker);
    }

    @Override
    @OnlyIn(Dist.CLIENT)
    public void appendHoverText(ItemStack stack, @Nullable World world,
                                List<ITextComponent> tooltip, ITooltipFlag flag) {
        tooltip.add(new TranslationTextComponent(getDescriptionId() + ".desc")
                .withStyle(TextFormatting.GRAY));
        tooltip.add(new TranslationTextComponent(getDescriptionId() + ".lore")
                .withStyle(TextFormatting.DARK_PURPLE, TextFormatting.ITALIC));
    }
}
