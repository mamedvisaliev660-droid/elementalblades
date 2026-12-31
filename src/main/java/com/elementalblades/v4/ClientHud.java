
package com.elementalblades.v4;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.AbstractGui;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.RenderGameOverlayEvent;
import net.minecraftforge.event.entity.player.PlayerInteractEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

@Mod.EventBusSubscriber(modid = Ids.MOD, value = Dist.CLIENT)
public final class ClientHud {
    @SubscribeEvent
    public static void draw(RenderGameOverlayEvent.Post e) {
        if (e.getType() != RenderGameOverlayEvent.ElementType.ALL) return;
        PlayerEntity p = Minecraft.getInstance().player;
        if (p == null || p.isSpectator()) return;
        int x = e.getWindow().getGuiScaledWidth() / 2 + 10;
        int y = e.getWindow().getGuiScaledHeight() - (p.getAirSupply() < p.getMaxAirSupply() ? 57 : 47);
        int fill = (int) (79 * Net.clientBreath / 100F);
        AbstractGui.fill(e.getMatrixStack(), x, y, x + 81, y + 5, 0xFF101830);
        AbstractGui.fill(e.getMatrixStack(), x + 1, y + 1, x + 1 + fill, y + 4, 0xFF35C8FF);
        AbstractGui.fill(e.getMatrixStack(), x + 1, y + 1, x + 1 + fill, y + 2, 0xFFC8F4FF);
    }

    @SubscribeEvent
    public static void swingAir(PlayerInteractEvent.LeftClickEmpty e) {
        if (e.getPlayer().isShiftKeyDown()) Net.CH.sendToServer(new Net.Switch());
    }
}
