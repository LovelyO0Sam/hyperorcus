
undefined4 FUN_0e079e00(uint *param_1,int param_2,int param_3)

{
  byte bVar1;
  uint uVar2;
  int iVar3;
  uint uVar4;
  uint uVar5;
  uint uVar6;
  uint *puVar7;
  undefined4 uVar8;
  uint *puVar9;
  uint uVar10;
  uint uVar11;
  undefined8 uVar12;
  uint local_2c [2];
  
  puVar7 = param_1 + param_2;
  do {
    if (puVar7 == param_1) {
      return 0;
    }
    uVar5 = *param_1;
    uVar4 = (uVar5 & 0x7fff) >> 0xb;
    uVar11 = uVar5 & 0x1ff;
    if (8 < uVar4) {
      return 0xffffffea;
    }
    bVar1 = *(byte *)(DAT_0e079ff8 + uVar4);
    if (uVar11 == 0x1ff) {
      uVar11 = 0xffffffff;
    }
    if (0x19ffffff < uVar5) {
      if (uVar5 >> 0x18 != 0x38) {
        return 0xffffff7a;
      }
      uVar4 = 1;
      goto LAB_0e079f8c;
    }
    switch(uVar5 >> 0x18) {
    case 0:
      *(uint *)(param_3 + 0x604) = uVar11;
      goto LAB_0e079e7c;
    case 1:
      *(uint *)(param_3 + 0x60c) = uVar11;
      goto LAB_0e079f8a;
    case 2:
      *(uint *)(param_3 + 0x610) = uVar11;
LAB_0e079e7c:
      uVar6 = 1;
LAB_0e079e7e:
      uVar4 = 1;
      uVar5 = uVar6;
      goto LAB_0e079e84;
    case 3:
    case 6:
      *(uint *)(param_3 + 0x608) = uVar11;
LAB_0e079f8a:
      uVar4 = 0;
LAB_0e079f8c:
      uVar6 = 0xffffffff;
      uVar5 = uVar4;
      goto LAB_0e079e84;
    case 4:
      uVar6 = 0;
      *(uint *)(param_3 + 0x600) = uVar11;
      goto LAB_0e079e7e;
    case 5:
      uVar6 = 0;
      uVar4 = 1;
      *(uint *)(param_3 + 0x604) = uVar11;
      uVar5 = 1;
      goto LAB_0e079e84;
    default:
      return 0xffffff7a;
    case 0x16:
      *(uint *)(param_3 + 0x560) = uVar11;
      break;
    case 0x17:
      *(uint *)(param_3 + 0x564) = uVar11;
      break;
    case 0x18:
      *(uint *)(param_3 + 0x568) = uVar11;
      break;
    case 0x19:
      *(uint *)(param_3 + 0x56c) = uVar11;
    }
    uVar4 = 1;
    uVar6 = *(ushort *)((int)param_1 + 2) & 1;
    uVar5 = 1;
LAB_0e079e84:
    if (uVar11 != 0xffffffff) {
      uVar8 = *(undefined4 *)(DAT_0e079ffc + (uVar11 >> 5) * 4);
      uVar10 = 1 << (uVar11 & 0x1f);
      puVar9 = (uint *)(DAT_0e07a000 + (uVar11 >> 5) * 4);
      uVar2 = *puVar9;
      *puVar9 = uVar2 | uVar10;
      if (((uVar10 & uVar2) == 0) && (iVar3 = FUN_0e075154(uVar8), iVar3 != 0)) {
        *puVar9 = *puVar9 & ~uVar10;
      }
      local_2c[0] = uVar11;
      if (uVar6 != 0xffffffff) {
        if (uVar6 == 0) {
          iVar3 = FUN_0e079de0(local_2c);
          *(int *)(iVar3 + 8) = 1 << (local_2c[0] & 0xff);
        }
        else {
          iVar3 = FUN_0e079de0(local_2c);
          *(int *)(iVar3 + 4) = 1 << (local_2c[0] & 0xff);
        }
      }
      if ((*param_1 & 0x8000) != 0) {
        uVar5 = 1;
        uVar4 = 0;
      }
      local_2c[0] = uVar11;
      uVar12 = FUN_0e079de0(local_2c);
      iVar3 = (int)uVar12 + local_2c[0] * 4;
      *(uint *)(iVar3 + 0x80) =
           (uint)bVar1 << 8 | (((uint)((ulonglong)uVar12 >> 0x20) & 0x7ff) >> 9) << 2 | uVar4 |
           DAT_0e07a004 & *(uint *)(iVar3 + 0x80) | uVar5 << 1;
      if ((int)(*param_1 << 0x10) < 0) {
        uVar4 = *puVar9;
        *puVar9 = uVar4 & ~uVar10;
        if (((uVar10 & uVar4) != 0) && (iVar3 = FUN_0e075044(uVar8), iVar3 != 0)) {
          *puVar9 = *puVar9 | uVar10;
        }
        uVar4 = 0;
      }
      else {
        uVar4 = (*param_1 & 0x3ffff) >> 0x11;
      }
      FUN_0e0849e4(uVar11,uVar4);
    }
    param_1 = param_1 + 1;
  } while( true );
}

