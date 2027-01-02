
undefined4 FUN_0e03e6e0(int *param_1,undefined4 param_2,int param_3,byte *param_4)

{
  byte bVar1;
  byte bVar2;
  byte bVar3;
  int iVar4;
  undefined4 uVar5;
  uint uVar6;
  ushort uVar7;
  int iVar8;
  undefined8 uVar9;
  undefined8 uVar10;
  int iVar11;
  undefined4 uStack_24;
  
  iVar11 = param_3;
  uStack_24 = param_4;
  uVar9 = FUN_0e03e31c(param_2);
  uVar6 = (uint)((ulonglong)uVar9 >> 0x20);
  if (param_3 == 0) {
LAB_0e03e744:
    if (param_4 != (byte *)0x0) {
      iVar4 = FUN_0e03e388(uVar6);
      iVar11 = DAT_0e03e7d8;
      if (iVar4 == 0) goto LAB_0e03e750;
      bVar3 = *param_4;
      iVar4 = *param_1 + (uint)bVar3 * 4;
      *(undefined4 *)(iVar4 + 0x510) = 0;
      *(undefined4 *)(iVar4 + 0x510) = 0;
      iVar4 = (int)uVar9 + 8;
      uVar7 = *(ushort *)(iVar11 + iVar4 * 2) & 0x1fdf;
      *(ushort *)(iVar11 + iVar4 * 2) = uVar7;
      bVar1 = param_4[1];
      if (bVar1 != 0) {
        iVar8 = *param_1 + (uint)bVar3 * 4;
        bVar2 = param_4[2];
        *(uint *)(iVar8 + 0x510) = *(uint *)(iVar8 + 0x510) & DAT_0e03e7e0;
        *(uint *)(iVar8 + 0x510) =
             (uVar6 & 0x1ff) << 4 | (bVar1 & 3) << 0x10 | (bVar2 & 1) << 0x14 |
             *(uint *)(iVar8 + 0x510);
        *(ushort *)(iVar11 + iVar4 * 2) = uVar7 | (ushort)bVar3 << 0xd | 0x20;
      }
    }
    uVar5 = DAT_0e03e7e4;
  }
  else {
    uVar10 = FUN_0e03e388(uVar6);
    if (((int)uVar10 != 0) || (iVar4 = FUN_0e03e3a0((int)((ulonglong)uVar10 >> 0x20)), iVar4 == 0))
    {
      iVar4 = DAT_0e03e7d8;
      iVar8 = (int)uVar9 + 8;
      if (((*(ushort *)(DAT_0e03e7d8 + iVar8 * 2) & 0x1c) == 0) ||
         (*(char *)(param_3 + 1) != '\x01')) {
        uStack_24 = (byte *)CONCAT13(1,(undefined3)uStack_24);
        FUN_0e042836(uVar6,(int)&uStack_24 + 3,param_3 + 1,param_3 + 2,param_3,0,iVar11);
        *(ushort *)(iVar4 + iVar8 * 2) = *(ushort *)(iVar4 + iVar8 * 2) | 3;
        goto LAB_0e03e744;
      }
    }
LAB_0e03e750:
    uVar5 = DAT_0e03e7dc;
  }
  return uVar5;
}

