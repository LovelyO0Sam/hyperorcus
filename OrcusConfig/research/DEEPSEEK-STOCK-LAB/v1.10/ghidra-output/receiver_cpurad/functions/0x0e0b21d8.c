
/* WARNING: Removing unreachable block (ram,0x0e0b243e) */

undefined8 FUN_0e0b21d8(uint param_1,uint param_2,uint param_3,uint param_4,uint *param_5)

{
  ulonglong uVar1;
  uint uVar2;
  uint uVar3;
  int iVar4;
  uint uVar5;
  uint uVar6;
  uint uVar7;
  uint uVar8;
  uint uVar9;
  uint uVar10;
  uint uVar11;
  uint uVar12;
  bool bVar13;
  
  if (param_4 == 0) {
    iVar4 = LZCOUNT(param_3);
    if (param_2 < param_3) {
      uVar6 = param_1;
      if (iVar4 != 0) {
        param_3 = param_3 << iVar4;
        uVar6 = param_1 << iVar4;
        param_2 = param_1 >> (0x20U - iVar4 & 0xff) | param_2 << iVar4;
      }
      uVar10 = param_3 >> 0x10;
      uVar7 = param_2 / uVar10;
      uVar8 = uVar7 * (param_3 & 0xffff);
      uVar5 = uVar6 >> 0x10 | (param_2 - uVar10 * uVar7) * 0x10000;
      if (uVar5 < uVar8) {
        bVar13 = CARRY4(param_3,uVar5);
        uVar5 = param_3 + uVar5;
        uVar11 = uVar7 - 1;
        if ((!bVar13) && (uVar5 < uVar8)) {
          uVar5 = uVar5 + param_3;
          uVar11 = uVar7 - 2;
        }
      }
      else {
        uVar11 = uVar7;
      }
      uVar9 = (uVar5 - uVar8) / uVar10;
      uVar2 = uVar9 * (param_3 & 0xffff);
      uVar7 = uVar6 & 0xffff | ((uVar5 - uVar8) - uVar10 * uVar9) * 0x10000;
      if (uVar7 < uVar2) {
        bVar13 = CARRY4(param_3,uVar7);
        uVar7 = param_3 + uVar7;
        uVar5 = uVar9 - 1;
        if ((!bVar13) && (uVar7 < uVar2)) {
          uVar7 = uVar7 + param_3;
          uVar5 = uVar9 - 2;
        }
      }
      else {
        uVar5 = uVar9;
      }
      uVar7 = uVar7 - uVar2;
      uVar5 = uVar5 | uVar11 << 0x10;
      uVar6 = 0;
    }
    else {
      if (iVar4 == 0) {
        param_2 = param_2 - param_3;
        uVar6 = 1;
        uVar5 = param_1;
      }
      else {
        param_3 = param_3 << iVar4;
        uVar5 = param_1 << iVar4;
        uVar6 = param_2 >> (0x20U - iVar4 & 0xff);
        uVar11 = param_3 >> 0x10;
        uVar7 = param_1 >> (0x20U - iVar4 & 0xff) | param_2 << iVar4;
        uVar10 = uVar6 / uVar11;
        uVar8 = uVar10 * (param_3 & 0xffff);
        uVar6 = uVar7 >> 0x10 | (uVar6 - uVar11 * uVar10) * 0x10000;
        if (uVar6 < uVar8) {
          bVar13 = CARRY4(param_3,uVar6);
          uVar6 = param_3 + uVar6;
          uVar2 = uVar10 - 1;
          if ((!bVar13) && (uVar6 < uVar8)) {
            uVar6 = uVar6 + param_3;
            uVar2 = uVar10 - 2;
          }
        }
        else {
          uVar2 = uVar10;
        }
        uVar9 = (uVar6 - uVar8) / uVar11;
        uVar10 = uVar9 * (param_3 & 0xffff);
        param_2 = uVar7 & 0xffff | ((uVar6 - uVar8) - uVar11 * uVar9) * 0x10000;
        if (param_2 < uVar10) {
          bVar13 = CARRY4(param_3,param_2);
          param_2 = param_3 + param_2;
          uVar6 = uVar9 - 1;
          if ((!bVar13) && (param_2 < uVar10)) {
            param_2 = param_2 + param_3;
            uVar6 = uVar9 - 2;
          }
        }
        else {
          uVar6 = uVar9;
        }
        param_2 = param_2 - uVar10;
        uVar6 = uVar6 | uVar2 << 0x10;
      }
      uVar11 = param_3 >> 0x10;
      uVar10 = param_2 / uVar11;
      uVar8 = uVar10 * (param_3 & 0xffff);
      uVar7 = uVar5 >> 0x10 | (param_2 - uVar11 * uVar10) * 0x10000;
      if (uVar7 < uVar8) {
        bVar13 = CARRY4(param_3,uVar7);
        uVar7 = param_3 + uVar7;
        uVar2 = uVar10 - 1;
        if ((!bVar13) && (uVar7 < uVar8)) {
          uVar7 = uVar7 + param_3;
          uVar2 = uVar10 - 2;
        }
      }
      else {
        uVar2 = uVar10;
      }
      uVar9 = (uVar7 - uVar8) / uVar11;
      uVar10 = uVar9 * (param_3 & 0xffff);
      uVar7 = uVar5 & 0xffff | ((uVar7 - uVar8) - uVar11 * uVar9) * 0x10000;
      if (uVar7 < uVar10) {
        bVar13 = CARRY4(param_3,uVar7);
        uVar7 = param_3 + uVar7;
        uVar5 = uVar9 - 1;
        if ((!bVar13) && (uVar7 < uVar10)) {
          uVar7 = uVar7 + param_3;
          uVar5 = uVar9 - 2;
        }
      }
      else {
        uVar5 = uVar9;
      }
      uVar7 = uVar7 - uVar10;
      uVar5 = uVar5 | uVar2 << 0x10;
    }
    if (param_5 != (uint *)0x0) {
      *param_5 = uVar7 >> iVar4;
      param_5[1] = 0;
    }
  }
  else if (param_2 < param_4) {
    if (param_5 != (uint *)0x0) {
      *param_5 = param_1;
      param_5[1] = param_2;
    }
    uVar6 = 0;
    uVar5 = 0;
  }
  else {
    iVar4 = LZCOUNT(param_4);
    if (iVar4 == 0) {
      if ((param_4 < param_2) || (param_3 <= param_1)) {
        bVar13 = param_1 < param_3;
        param_1 = param_1 - param_3;
        param_2 = (param_2 - param_4) - (uint)bVar13;
        uVar5 = 1;
      }
      else {
        uVar5 = 0;
      }
      if (param_5 != (uint *)0x0) {
        *param_5 = param_1;
        param_5[1] = param_2;
      }
    }
    else {
      uVar9 = 0x20 - iVar4;
      uVar8 = param_1 << iVar4;
      uVar7 = param_3 >> (uVar9 & 0xff) | param_4 << iVar4;
      uVar5 = param_2 >> (uVar9 & 0xff);
      uVar11 = uVar7 >> 0x10;
      uVar6 = param_1 >> (uVar9 & 0xff) | param_2 << iVar4;
      uVar10 = uVar5 / uVar11;
      uVar2 = uVar10 * (uVar7 & 0xffff);
      uVar5 = uVar6 >> 0x10 | (uVar5 - uVar11 * uVar10) * 0x10000;
      if (uVar5 < uVar2) {
        bVar13 = CARRY4(uVar7,uVar5);
        uVar5 = uVar7 + uVar5;
        uVar3 = uVar10 - 1;
        if ((!bVar13) && (uVar5 < uVar2)) {
          uVar5 = uVar5 + uVar7;
          uVar3 = uVar10 - 2;
        }
      }
      else {
        uVar3 = uVar10;
      }
      uVar10 = (uVar5 - uVar2) / uVar11;
      uVar12 = uVar10 * (uVar7 & 0xffff);
      uVar6 = uVar6 & 0xffff | ((uVar5 - uVar2) - uVar11 * uVar10) * 0x10000;
      if (uVar6 < uVar12) {
        bVar13 = CARRY4(uVar7,uVar6);
        uVar6 = uVar7 + uVar6;
        uVar5 = uVar10 - 1;
        if ((!bVar13) && (uVar6 < uVar12)) {
          uVar6 = uVar6 + uVar7;
          uVar5 = uVar10 - 2;
        }
      }
      else {
        uVar5 = uVar10;
      }
      uVar5 = uVar5 | uVar3 << 0x10;
      uVar1 = (ulonglong)uVar5 * (ulonglong)(param_3 << iVar4);
      if (CONCAT44(uVar6 - uVar12,uVar8) < uVar1) {
        uVar5 = uVar5 - 1;
        uVar1 = uVar1 - CONCAT44(uVar7,param_3 << iVar4);
      }
      if (param_5 != (uint *)0x0) {
        uVar6 = ((uVar6 - uVar12) - (int)(uVar1 >> 0x20)) - (uint)(uVar8 < (uint)uVar1);
        *param_5 = uVar6 << (uVar9 & 0xff) | uVar8 - (uint)uVar1 >> iVar4;
        param_5[1] = uVar6 >> iVar4;
      }
    }
    uVar6 = 0;
  }
  return CONCAT44(uVar6,uVar5);
}

