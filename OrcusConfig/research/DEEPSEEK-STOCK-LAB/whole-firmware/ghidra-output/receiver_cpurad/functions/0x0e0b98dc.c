
int FUN_0e0b98dc(int *param_1,undefined4 param_2,int *param_3)

{
  byte bVar1;
  byte bVar2;
  int iVar3;
  uint uVar4;
  ushort uVar5;
  byte *pbVar6;
  int *piVar7;
  int iVar8;
  int iVar9;
  uint uVar10;
  int iVar11;
  uint uVar12;
  int iVar13;
  uint uVar14;
  undefined8 uVar15;
  undefined1 local_2a;
  byte local_29 [5];
  
  uVar15 = FUN_0e0b9430(param_2);
  uVar4 = (uint)((ulonglong)uVar15 >> 0x20);
  iVar9 = (int)uVar15;
  iVar11 = *param_3;
  uVar10 = (uint)*(byte *)(param_1 + 1);
  if (iVar11 == 0) {
LAB_0e0b9944:
    pbVar6 = (byte *)param_3[1];
    if (pbVar6 != (byte *)0x0) {
      bVar1 = *pbVar6;
      uVar12 = (uint)bVar1;
      iVar13 = *(int *)(pbVar6 + 4);
      iVar3 = FUN_0e0b9540((char)param_1[1],uVar4);
      iVar11 = DAT_0e0b9aa8;
      if (iVar3 == 0) {
        iVar3 = uVar10 * 0x58 + iVar9 + 8;
        uVar5 = *(ushort *)(DAT_0e0b9aa8 + iVar3 * 2) & 0x1fdf;
        *(ushort *)(DAT_0e0b9aa8 + iVar3 * 2) = uVar5;
        if (iVar13 != 0) {
          if (3 < uVar12) goto LAB_0e0b9964;
          bVar2 = **(byte **)(param_3[1] + 4);
          uVar14 = (uint)bVar2;
          iVar13 = *param_1 + uVar14 * 4;
          if (uVar12 == 0) {
            *(undefined4 *)(iVar13 + 0x510) = 0;
            *(undefined4 *)(iVar13 + 0x510) = 0;
          }
          else {
            *(uint *)(iVar13 + 0x510) = *(uint *)(iVar13 + 0x510) & 0xfffffffc;
            iVar13 = *param_1 + uVar14 * 4;
            *(uint *)(iVar13 + 0x510) = *(uint *)(iVar13 + 0x510) & 0xfffce00f;
            *(uint *)(iVar13 + 0x510) =
                 (uVar4 & 0x1ff) << 4 | uVar12 << 0x10 | *(uint *)(iVar13 + 0x510);
            *(short *)(iVar11 + (uVar10 * 0x58 + uVar14) * 2 + 0x9c) =
                 (short)((ulonglong)uVar15 >> 0x20);
            *(ushort *)(iVar11 + iVar3 * 2) = uVar5 | (ushort)bVar2 << 0xd | 0x20;
          }
        }
      }
      else if (iVar13 != 0) goto LAB_0e0b9964;
      iVar11 = uVar10 * 0x58 + iVar9 + 8;
      *(ushort *)(DAT_0e0b9aa8 + iVar11 * 2) =
           *(ushort *)(DAT_0e0b9aa8 + iVar11 * 2) & 0xffe3 | (ushort)bVar1 << 2;
    }
    piVar7 = (int *)param_3[2];
    if (piVar7 != (int *)0x0) {
      iVar13 = *piVar7;
      iVar3 = piVar7[1];
      FUN_0e0b9444(param_1,uVar4);
      iVar11 = DAT_0e0b9aa8;
      if (iVar13 != 0) {
        iVar8 = (uint)*(byte *)(param_1 + 1) * 0xb0;
        if ((iVar13 == *(int *)(DAT_0e0b9aa8 + iVar8)) &&
           (iVar3 == *(int *)(DAT_0e0b9aa8 + iVar8 + 4))) {
          uVar4 = 0;
        }
        else {
          iVar8 = FUN_0e0b9324((uint)*(byte *)(param_1 + 1) * 0xb0 + DAT_0e0b9aa8 + 0x98,local_29);
          if (iVar8 != DAT_0e0b9ab0) {
            return iVar8;
          }
          uVar4 = (uint)local_29[0];
        }
        *(int *)(iVar11 + ((uint)*(byte *)(param_1 + 1) * 0x16 + uVar4) * 8) = iVar13;
        *(int *)(iVar11 + ((uint)*(byte *)(param_1 + 1) * 0x16 + uVar4) * 8 + 4) = iVar3;
        iVar9 = (uint)*(byte *)(param_1 + 1) * 0x58 + iVar9 + 8;
        *(ushort *)(iVar11 + iVar9 * 2) =
             *(ushort *)(iVar11 + iVar9 * 2) | (ushort)(uVar4 << 9) | 0x100;
      }
    }
    iVar9 = DAT_0e0b9ab0;
  }
  else {
    iVar3 = FUN_0e0b9540(uVar10);
    if ((iVar3 == 0) || (iVar3 = FUN_0e0b9564(uVar10), iVar3 == 0)) {
      local_2a = 0;
      local_29[0] = 0;
      FUN_0e0c1af8(uVar4,&local_2a,local_29,iVar11,0,0);
      iVar11 = uVar10 * 0x58 + iVar9 + 8;
      *(ushort *)(DAT_0e0b9aa8 + iVar11 * 2) = *(ushort *)(DAT_0e0b9aa8 + iVar11 * 2) & 0xfffd | 1;
      goto LAB_0e0b9944;
    }
LAB_0e0b9964:
    iVar9 = DAT_0e0b9aac;
  }
  return iVar9;
}

