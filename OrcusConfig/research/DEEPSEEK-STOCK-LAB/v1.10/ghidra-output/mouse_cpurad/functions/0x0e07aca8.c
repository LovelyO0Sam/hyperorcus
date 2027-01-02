
undefined4 FUN_0e07aca8(int *param_1,undefined4 param_2,int *param_3,byte *param_4)

{
  byte bVar1;
  byte bVar2;
  byte bVar3;
  int iVar4;
  undefined4 uVar5;
  uint uVar6;
  uint extraout_r2;
  int extraout_r3;
  int iVar7;
  int iVar8;
  uint uVar9;
  undefined8 uVar10;
  undefined1 auStackY_b0 [128];
  int *piVar11;
  int *piVar12;
  byte *pbVar13;
  
  piVar11 = param_1;
  piVar12 = param_3;
  pbVar13 = param_4;
  uVar10 = FUN_0e07a624(param_2);
  uVar6 = (uint)((ulonglong)uVar10 >> 0x20);
  iVar8 = (int)uVar10;
  uVar9 = extraout_r2;
  iVar4 = extraout_r3;
  if (param_3 == (int *)0x0) {
LAB_0e07ad20:
    if (param_4 != (byte *)0x0) {
      iVar4 = FUN_0e07a734((char)param_1[1],uVar6,uVar9,iVar4,piVar11,param_2,piVar12,pbVar13);
      if (iVar4 == 0) goto LAB_0e07ad2e;
      bVar1 = *param_4;
      iVar4 = *param_1 + (uint)bVar1 * 4;
      *(undefined4 *)(iVar4 + 0x510) = 0;
      *(undefined4 *)(iVar4 + 0x510) = 0;
      iVar4 = DAT_0e07adc0;
      iVar7 = (uint)*(byte *)(param_1 + 1) * 0x58 + iVar8 + 8;
      *(ushort *)(DAT_0e07adc0 + iVar7 * 2) = *(ushort *)(DAT_0e07adc0 + iVar7 * 2) & 0x1fdf;
      bVar2 = param_4[1];
      if (bVar2 != 0) {
        bVar3 = param_4[2];
        iVar7 = (uint)bVar1 * 4 + *param_1;
        *(uint *)(iVar7 + 0x510) = *(uint *)(iVar7 + 0x510) & DAT_0e07adc8;
        *(uint *)(iVar7 + 0x510) =
             (uVar6 & 0x1ff) << 4 | (bVar2 & 3) << 0x10 | (bVar3 & 1) << 0x14 |
             *(uint *)(iVar7 + 0x510);
        iVar8 = (uint)*(byte *)(param_1 + 1) * 0x58 + iVar8 + 8;
        *(ushort *)(iVar4 + iVar8 * 2) =
             *(ushort *)(iVar4 + iVar8 * 2) | (ushort)bVar1 << 0xd | 0x20;
      }
    }
    uVar5 = DAT_0e07adcc;
  }
  else {
    uVar9 = (uint)*(byte *)(param_1 + 1);
    iVar4 = FUN_0e07a734(uVar9);
    if (((iVar4 != 0) || (iVar4 = FUN_0e07a758(uVar9), iVar4 == 0)) &&
       ((iVar7 = DAT_0e07adc0,
        (*(ushort *)(DAT_0e07adc0 + (uVar9 * 0x58 + iVar8 + 8) * 2) & 0x1c) == 0 ||
        (*(char *)((int)param_3 + 1) != '\x01')))) {
      pbVar13 = (byte *)CONCAT13(1,(int3)pbVar13);
      param_2 = 0;
      FUN_0e084eec(uVar6,auStackY_b0 + 0x8f,(int)param_3 + 1,(int)param_3 + 2,param_3,0,piVar12);
      iVar4 = (uint)*(byte *)(param_1 + 1) * 0x58 + iVar8 + 8;
      uVar9 = *(ushort *)(iVar7 + iVar4 * 2) | 3;
      *(short *)(iVar7 + iVar4 * 2) = (short)uVar9;
      piVar11 = param_3;
      goto LAB_0e07ad20;
    }
LAB_0e07ad2e:
    uVar5 = DAT_0e07adc4;
  }
  return uVar5;
}

