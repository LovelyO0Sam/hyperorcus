
/* WARNING: Control flow encountered bad instruction data */

void FUN_0e0892b0(undefined2 *param_1)

{
  undefined2 uVar1;
  
  uVar1 = SUB42(param_1,0);
  *param_1 = uVar1;
  param_1[8] = uVar1;
  param_1[0x10] = uVar1;
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}

