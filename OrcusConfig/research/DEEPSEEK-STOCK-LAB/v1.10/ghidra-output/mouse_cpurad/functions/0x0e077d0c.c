
undefined4 FUN_0e077d0c(int param_1,int param_2,undefined4 param_3,undefined4 param_4)

{
  byte bVar1;
  ushort uVar2;
  uint uVar3;
  uint uVar4;
  byte bVar5;
  uint uVar6;
  uint uVar7;
  uint uVar8;
  int iVar9;
  int iVar10;
  uint *puVar11;
  int iVar12;
  undefined8 uVar13;
  
  bVar1 = *(byte *)(param_2 + 0x18);
  iVar10 = *(int *)(param_1 + 4);
  uVar8 = bVar1 & 0x7f;
  iVar12 = *(int *)(iVar10 + 0x10);
  iVar9 = *(int *)(*(int *)(param_1 + 0x10) + 0xac);
  if ((bVar1 & 0x7f) == 0) {
    uVar13 = FUN_0e083116(iVar10);
    uVar2 = *(ushort *)(param_2 + 0x1a);
    uVar8 = *(uint *)uVar13 & 0xfffffffc;
    if (uVar2 == 0x20) {
      uVar8 = uVar8 | 1;
    }
    else if (uVar2 < 0x21) {
      if (uVar2 == 8) {
        uVar8 = uVar8 | 3;
      }
      else {
        if (uVar2 != 0x10) {
          return 0xffffffea;
        }
        uVar8 = uVar8 | 2;
      }
    }
    else if (uVar2 != 0x40) {
      return 0xffffffea;
    }
    if ((int)((ulonglong)uVar13 >> 0x20) == 0) {
      *(undefined4 *)(iVar12 + 0x10) = 0x10;
      do {
      } while (*(int *)(iVar12 + 0x10) << 0x1b < 0);
    }
    else {
      FUN_0e083100(iVar10,0);
    }
    *(uint *)uVar13 = uVar8 | 0x8000;
    FUN_0e0830d4(*(undefined4 *)(param_1 + 4),*(undefined1 *)(param_2 + 0x18),1);
  }
  else {
    if ((char)bVar1 < '\0') {
      if ((*(byte *)(iVar9 + 0x36e) != 0) && (*(byte *)(iVar9 + 0x36e) - 1 < uVar8)) {
        return 0xffffffea;
      }
      iVar10 = uVar8 + 0x48;
    }
    else {
      iVar10 = uVar8 + 0x58;
    }
    puVar11 = (uint *)(iVar12 + iVar10 * 0x20);
    uVar2 = *(ushort *)(param_2 + 0x1a);
    uVar3 = uVar2 & 0x7ff;
    uVar7 = DAT_0e077f74 & *puVar11 | uVar3;
    bVar5 = *(byte *)(param_2 + 0x19) & 3;
    if (bVar5 == 2) {
      uVar7 = uVar7 | 0x10080000;
    }
    else if (bVar5 == 3) {
      uVar7 = uVar7 | 0x100c0000;
    }
    else {
      if (bVar5 != 1) {
        return 0xffffffea;
      }
      uVar7 = uVar7 | 0x40000;
    }
    if (((char)bVar1 < '\0') && ((uVar2 & 0x7ff) != 0)) {
      uVar3 = uVar3 + 3 >> 2;
      uVar3 = ((uVar2 & 0x1fff) >> 0xb) * uVar3 + uVar3;
      if ((int)((uint)*(byte *)(iVar9 + 0x36a) << 0x1f) < 0) {
        uVar6 = -(1 << uVar8);
        if ((uVar6 & *(ushort *)(iVar9 + 0x340)) != 0) {
          for (uVar4 = (uint)(byte)(*(char *)(iVar9 + 0x36e) - 1); uVar4 != 0; uVar4 = uVar4 - 1) {
            iVar10 = FUN_0e0828ba(param_1,uVar4 & 0xff | 0x80,1,uVar6,param_4);
            uVar2 = *(ushort *)(iVar9 + 0x340);
            uVar6 = (uint)uVar2;
            if ((*(byte *)(iVar10 + 0x14) & 1) == 0) {
              if ((int)((uint)(uVar2 >> (uVar4 & 0xff)) << 0x1f) < 0) {
                uVar6 = uVar6 & ~(1 << (uVar4 & 0xff));
                *(short *)(iVar9 + 0x340) = (short)uVar6;
              }
            }
            else {
              uVar6 = (uint)(uVar2 >> (uVar4 & 0xff));
              if ((int)(uVar6 << 0x1f) < 0) break;
            }
          }
        }
        if (uVar8 == 1) {
          if (*(ushort *)(iVar9 + 0x348) < 0x21) {
            uVar6 = (uint)*(ushort *)(iVar9 + 0x346) + (uint)*(ushort *)(iVar9 + 0x348);
          }
          else {
            uVar6 = *(ushort *)(iVar9 + 0x346) + 0x20;
          }
        }
        else {
          iVar10 = *(int *)(*(int *)(param_1 + 4) + 0x10) + uVar8 * 4;
          uVar6 = (*(uint *)(iVar10 + 0xfc) >> 0x10) + (*(uint *)(iVar10 + 0xfc) & 0xffff);
        }
        uVar4 = uVar3;
        if ((int)((uint)(*(ushort *)(iVar9 + 0x340) >> uVar8) << 0x1f) < 0) {
          iVar10 = *(int *)(*(int *)(param_1 + 4) + 0x10) + uVar8 * 4;
          uVar4 = *(uint *)(iVar10 + 0x100) >> 0x10;
          if (uVar6 != (*(uint *)(iVar10 + 0x100) & 0xffff)) {
            return 0xfffffff4;
          }
          if (uVar4 < uVar3) {
            return 0xfffffff4;
          }
        }
        if ((*(ushort *)(iVar9 + (uVar8 + 0x1a4) * 2) < uVar4) ||
           ((uint)*(ushort *)(iVar9 + 0x344) < uVar6 + uVar4)) {
          return 0xfffffff4;
        }
        *(uint *)(*(int *)(*(int *)(param_1 + 4) + 0x10) + (uVar8 + 0x3f) * 4 + 4) =
             uVar6 | uVar4 << 0x10;
      }
      else if (*(uint *)(iVar12 + uVar8 * 4 + 0x100) >> 0x10 < uVar3) {
        return 0xfffffff4;
      }
      *(ushort *)(iVar9 + 0x340) = (ushort)(1 << uVar8) | *(ushort *)(iVar9 + 0x340);
      uVar7 = (bVar1 & 0xf) << 0x16 | uVar7 & 0xfc3fffff;
      FUN_0e083100(*(undefined4 *)(param_1 + 4),uVar8);
    }
    FUN_0e0830d4(*(undefined4 *)(param_1 + 4),*(undefined1 *)(param_2 + 0x18),1);
    *puVar11 = uVar7 | 0x8000;
    if ((*(byte *)(param_2 + 0x19) & 3) == 1) {
      *(uint *)(iVar9 + 0x334) =
           *(uint *)(iVar9 + 0x334) |
           1 << uVar8 + ((~(uint)*(byte *)(param_2 + 0x18) & 0xff) >> 7) * 0x10;
    }
  }
  return 0;
}

