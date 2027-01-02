
int FUN_0e03e560(int *param_1,undefined4 param_2,int *param_3)

{
  byte bVar1;
  byte bVar2;
  int iVar3;
  int iVar4;
  undefined4 uVar5;
  uint uVar6;
  uint uVar7;
  ushort uVar8;
  byte *pbVar9;
  int *piVar10;
  int iVar11;
  uint uVar12;
  int iVar13;
  uint uVar14;
  undefined8 uVar15;
  undefined8 uVar16;
  undefined1 local_22;
  byte local_21 [5];
  
  uVar15 = FUN_0e03e31c(param_2);
  uVar7 = (uint)((ulonglong)uVar15 >> 0x20);
  iVar3 = (int)uVar15;
  if (*param_3 == 0) {
LAB_0e03e5bc:
    pbVar9 = (byte *)param_3[1];
    if (pbVar9 != (byte *)0x0) {
      bVar1 = *pbVar9;
      uVar12 = (uint)bVar1;
      uVar16 = FUN_0e03e388(uVar7,*(undefined4 *)(pbVar9 + 4));
      piVar10 = DAT_0e03e6d0;
      iVar11 = (int)((ulonglong)uVar16 >> 0x20);
      if ((int)uVar16 == 0) {
        iVar13 = iVar3 + 8;
        uVar8 = *(ushort *)((int)DAT_0e03e6d0 + iVar13 * 2) & 0x1fdf;
        *(ushort *)((int)DAT_0e03e6d0 + iVar13 * 2) = uVar8;
        if (iVar11 != 0) {
          if (3 < uVar12) goto LAB_0e03e5ce;
          bVar2 = **(byte **)(param_3[1] + 4);
          uVar14 = (uint)bVar2;
          iVar11 = *param_1 + uVar14 * 4;
          if (uVar12 == 0) {
            *(undefined4 *)(iVar11 + 0x510) = 0;
            *(undefined4 *)(iVar11 + 0x510) = 0;
          }
          else {
            *(uint *)(iVar11 + 0x510) = *(uint *)(iVar11 + 0x510) & 0xfffffffc;
            iVar11 = *param_1 + uVar14 * 4;
            uVar6 = *(uint *)(iVar11 + 0x510);
            *(ushort *)((int)piVar10 + iVar13 * 2) = uVar8 | (ushort)bVar2 << 0xd | 0x20;
            *(uint *)(iVar11 + 0x510) = uVar6 & 0xfffce00f;
            *(uint *)(iVar11 + 0x510) =
                 (uVar7 & 0x1ff) << 4 | uVar12 << 0x10 | *(uint *)(iVar11 + 0x510);
            *(short *)((int)piVar10 + uVar14 * 2 + 0x9c) = (short)((ulonglong)uVar15 >> 0x20);
          }
        }
      }
      else if (iVar11 != 0) goto LAB_0e03e5ce;
      *(ushort *)((int)DAT_0e03e6d0 + (iVar3 + 8) * 2) =
           *(ushort *)((int)DAT_0e03e6d0 + (iVar3 + 8) * 2) & 0xffe3 | (ushort)bVar1 << 2;
    }
    piVar10 = (int *)param_3[2];
    if (piVar10 != (int *)0x0) {
      iVar11 = *piVar10;
      iVar13 = piVar10[1];
      FUN_0e03e420(uVar7);
      piVar10 = DAT_0e03e6d0;
      if (iVar11 != 0) {
        if ((iVar11 == *DAT_0e03e6d0) && (iVar13 == DAT_0e03e6d0[1])) {
          uVar7 = 0;
        }
        else {
          iVar4 = FUN_0e03e284(DAT_0e03e6dc,local_21);
          if (iVar4 != DAT_0e03e6d8) {
            return iVar4;
          }
          uVar7 = (uint)local_21[0];
        }
        piVar10[uVar7 * 2 + 1] = iVar13;
        uVar8 = *(ushort *)((int)piVar10 + (iVar3 + 8) * 2);
        piVar10[uVar7 * 2] = iVar11;
        *(ushort *)((int)piVar10 + (iVar3 + 8) * 2) = uVar8 | (ushort)(uVar7 << 9) | 0x100;
      }
    }
    iVar3 = DAT_0e03e6d8;
  }
  else {
    uVar16 = FUN_0e03e388(uVar7);
    uVar5 = (undefined4)((ulonglong)uVar16 >> 0x20);
    if ((int)uVar16 == 0) {
LAB_0e03e588:
      local_22 = 0;
      local_21[0] = 0;
      FUN_0e042836(uVar7,&local_22,local_21,uVar5,0,0);
      *(ushort *)((int)DAT_0e03e6d0 + (iVar3 + 8) * 2) =
           *(ushort *)((int)DAT_0e03e6d0 + (iVar3 + 8) * 2) & 0xfffd | 1;
      goto LAB_0e03e5bc;
    }
    uVar16 = FUN_0e03e3a0(uVar7);
    uVar5 = (undefined4)((ulonglong)uVar16 >> 0x20);
    if ((int)uVar16 == 0) goto LAB_0e03e588;
LAB_0e03e5ce:
    iVar3 = DAT_0e03e6d4;
  }
  return iVar3;
}

