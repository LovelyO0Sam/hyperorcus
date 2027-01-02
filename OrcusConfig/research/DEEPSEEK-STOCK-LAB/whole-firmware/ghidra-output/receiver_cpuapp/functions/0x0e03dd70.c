
undefined4 FUN_0e03dd70(uint *param_1,int param_2,int param_3)

{
  byte bVar1;
  int iVar2;
  uint uVar3;
  uint uVar4;
  uint *puVar5;
  uint uVar6;
  uint uVar7;
  uint *puVar8;
  uint uVar9;
  undefined8 uVar10;
  uint local_2c [2];
  
  puVar5 = param_1 + param_2;
  do {
    if (puVar5 == param_1) {
      return 0;
    }
    uVar4 = *param_1;
    uVar6 = (uVar4 & 0x7fff) >> 0xb;
    uVar7 = uVar4 & 0x1ff;
    if (8 < uVar6) {
      return 0xffffffea;
    }
    bVar1 = *(byte *)(DAT_0e03dee4 + uVar6);
    if (uVar7 == 0x1ff) {
      uVar7 = 0xffffffff;
    }
    if (0x6ffffff < uVar4) {
      if (uVar4 >> 0x18 != 0x38) {
        return 0xffffff7a;
      }
      uVar4 = 1;
      goto LAB_0e03de9a;
    }
    switch(uVar4 >> 0x18) {
    case 1:
      *(uint *)(param_3 + 0x60c) = uVar7;
      break;
    case 2:
      *(uint *)(param_3 + 0x610) = uVar7;
      goto LAB_0e03ddd6;
    case 3:
    case 6:
      *(uint *)(param_3 + 0x608) = uVar7;
      break;
    case 4:
      uVar3 = 0;
      *(uint *)(param_3 + 0x600) = uVar7;
      goto LAB_0e03ddd8;
    case 5:
      uVar4 = 1;
      uVar3 = 0;
      uVar6 = 1;
      *(uint *)(param_3 + 0x604) = uVar7;
      goto LAB_0e03ddde;
    default:
      *(uint *)(param_3 + 0x604) = uVar7;
LAB_0e03ddd6:
      uVar3 = 1;
LAB_0e03ddd8:
      uVar4 = uVar3;
      uVar6 = 1;
      goto LAB_0e03ddde;
    }
    uVar4 = 0;
LAB_0e03de9a:
    uVar3 = 0xffffffff;
    uVar6 = uVar4;
LAB_0e03ddde:
    if (uVar7 != 0xffffffff) {
      puVar8 = (uint *)(DAT_0e03dee8 + (uVar7 >> 5) * 4);
      uVar9 = 1 << (uVar7 & 0x1f);
      *puVar8 = *puVar8 | uVar9;
      local_2c[0] = uVar7;
      if (uVar3 != 0xffffffff) {
        if (uVar3 == 0) {
          uVar10 = FUN_0e03dd50(local_2c);
          uVar4 = (uint)((ulonglong)uVar10 >> 0x20);
          *(int *)((int)uVar10 + 8) = 1 << (local_2c[0] & 0xff);
        }
        else {
          uVar10 = FUN_0e03dd50(local_2c);
          uVar4 = (uint)((ulonglong)uVar10 >> 0x20);
          *(int *)((int)uVar10 + 4) = 1 << (local_2c[0] & 0xff);
        }
      }
      uVar3 = *param_1;
      if ((uVar3 & 0x8000) != 0) {
        uVar4 = 1;
        uVar6 = 0;
      }
      local_2c[0] = uVar7;
      uVar10 = FUN_0e03dd50(local_2c,uVar4);
      iVar2 = (int)uVar10 + local_2c[0] * 4;
      *(uint *)(iVar2 + 0x80) =
           (uint)bVar1 << 8 | ((uVar3 & 0x7ff) >> 9) << 2 | uVar6 |
           *(uint *)(iVar2 + 0x80) & 0xfffcf0f0 | (int)((ulonglong)uVar10 >> 0x20) << 1;
      if ((int)(*param_1 << 0x10) < 0) {
        *puVar8 = *puVar8 & ~uVar9;
        uVar4 = 0;
      }
      else {
        uVar4 = (*param_1 & 0x3ffff) >> 0x11;
      }
      FUN_0e0426e6(uVar7,uVar4);
    }
    param_1 = param_1 + 1;
  } while( true );
}

