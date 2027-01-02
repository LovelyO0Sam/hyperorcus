
/* WARNING: Removing unreachable block (ram,0x0e084442) */
/* WARNING: Removing unreachable block (ram,0x0e084448) */

void FUN_0e0791c4(uint *param_1,uint param_2)

{
  undefined4 *puVar1;
  undefined4 uVar2;
  undefined4 extraout_r1;
  code *pcVar3;
  code *extraout_r2;
  uint uVar4;
  uint *puVar5;
  uint uVar6;
  
  puVar1 = DAT_0e07921c;
  if (param_2 == 0) {
    DAT_0e07921c[0x111] = DAT_0e07921c[0x111] & 0xfffffffc;
    FUN_0e076510(param_1 + 0x1d,1);
  }
  else {
    FUN_0e076490(param_1 + 0x1d,1);
    if (param_2 == 2) {
      puVar1[0x111] = puVar1[0x111] & 0xfffffffc | 2;
    }
    else {
      puVar1[0x111] = param_2 & 1 | puVar1[0x111] & 0xfffffffc;
    }
  }
  puVar1 = DAT_0e07921c;
  *DAT_0e07921c = 1;
  uVar2 = 0;
  uVar6 = *param_1;
  *param_1 = uVar6 & 0xfffffdff;
  pcVar3 = (code *)0x0;
  if ((uVar6 & 0x200) != 0) {
    puVar5 = param_1 + 7;
    for (uVar4 = 0; (int)uVar4 < (int)(uint)(byte)param_1[6]; uVar4 = uVar4 + 1) {
      if (((int)((param_1[1] >> (uVar4 & 0xff)) << 0x1f) < 0) &&
         (pcVar3 = (code *)puVar5[7], pcVar3 != (code *)0x0)) {
        puVar5[7] = 0;
        (*pcVar3)(puVar5,0);
        uVar2 = extraout_r1;
        pcVar3 = extraout_r2;
      }
      puVar5 = puVar5 + 9;
    }
    if ((uVar6 & 0x100) != 0) {
      FUN_0e07da7c(param_1 + 2,uVar2,pcVar3,puVar1);
      return;
    }
  }
  return;
}

